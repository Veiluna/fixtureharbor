"""Pure transformations for a local synthetic case draft."""
import copy
import json

from .core import Invalid, keys, validate_request
from .environment import TOKEN, resolve, validate_environment
from .runner import validate_case_structure

OPERATIONS = {}


def draft_info(case, environment):
    validate_case_structure(case, allow_empty=True)
    status = draft_status(case, environment)
    return {"source": draft_text(case), "runnable": status == "ready", "status": status}


def draft_status(case, environment):
    if not case["steps"]:
        return "incomplete"
    if any(isinstance(step["request"], dict) and
           ("method" not in step["request"] or "path" not in step["request"]) for step in case["steps"]):
        return "incomplete"
    try:
        expanded = resolve(case, environment)
    except Invalid:
        return "environment"
    try:
        validate_case_structure(expanded)
        for step in expanded["steps"]:
            validate_request(step["request"])
    except Invalid:
        return "incomplete"
    return "ready"


def draft_text(value):
    return json.dumps(value, indent=2, ensure_ascii=True, allow_nan=False)


def step_at(case, index):
    if type(index) is not int or not 0 <= index < len(case["steps"]):
        raise Invalid("invalid draft step index")
    return case["steps"][index]


def copy_step(case, payload):
    index = payload.get("index")
    step = step_at(case, index)
    case["steps"].insert(index + 1, copy.deepcopy(step))


OPERATIONS["copy"] = copy_step


def change_draft(case, payload, environment=None):
    keys(payload, {"case_source", "environment_source", "operation", "index", "value", "end", "original_source"}, "draft")
    environment = {} if environment is None else environment
    validate_environment(environment)
    validate_case_structure(case, allow_empty=True)
    operation = payload.get("operation")
    if operation == "open":
        return draft_info(case, environment)
    if not isinstance(operation, str) or operation not in OPERATIONS:
        raise Invalid("invalid draft operation")
    result = OPERATIONS[operation](case, {**payload, "environment": environment})
    return draft_info(case, environment) if result is None else result


def delete_step(case, payload):
    index = payload.get("index")
    step_at(case, index)
    del case["steps"][index]


OPERATIONS["delete"] = delete_step


def move_step(case, payload):
    index = payload.get("index")
    step_at(case, index)
    direction = payload.get("value")
    if type(direction) is not int or direction not in (-1, 1):
        raise Invalid("invalid draft move")
    step_at(case, index + direction)
    case["steps"].insert(index + direction, case["steps"].pop(index))


OPERATIONS["move"] = move_step


FIELDS = {}


def save_field(case, payload):
    index = payload.get("index")
    step = step_at(case, index)
    edit = payload.get("value")
    keys(edit, {"field", "text", "remove"}, "draft edit")
    field = edit.get("field")
    if not isinstance(field, str) or field not in FIELDS:
        raise Invalid("unknown draft field")
    container, key, parse, clearable = FIELDS[field]
    if "remove" in edit and type(edit["remove"]) is not bool:
        raise Invalid("invalid field removal flag")
    value = step.setdefault(container, {})
    if edit.get("remove"):
        if not clearable:
            raise Invalid("required field cannot be removed")
        value.pop(key, None)
    else:
        text = edit.get("text")
        if not isinstance(text, str):
            raise Invalid("draft editor requires text")
        value[key] = parse(text)
    if container == "request":
        # Check the edited field independently so a blank template can be filled one field at a time.
        probe = {"method": "GET", "path": "/", key: value.get(key)} if key in value else {"method": "GET", "path": "/"}
        environment = payload["environment"]
        if key == "path" and check_partial_path(probe["path"], environment):
            return
        validate_request(resolve(probe, environment))


def check_partial_path(path, environment):
    """Validate the known parts of an unbound path. Fully bound paths use the request validator."""
    fragments = TOKEN.split(path)
    if all(name in environment for name in fragments[1::2]):
        return False

    needs_leading_slash = True
    for index, fragment in enumerate(fragments):
        if index % 2:
            if fragment not in environment:
                # An unknown before the first real character can supply the leading slash.
                needs_leading_slash = False
                continue
            fragment = environment[fragment]
            if not isinstance(fragment, str):
                raise Invalid("path variable must be a string")
        if not fragment:
            continue
        if "?" in fragment or "#" in fragment or (needs_leading_slash and not fragment.startswith("/")):
            raise Invalid("path must start with /; query is separate")
        needs_leading_slash = False
    return True


def text_value(text):
    if not text.strip():
        raise Invalid("draft field requires nonempty text")
    return text


FIELDS["method"] = ("request", "method", text_value, False)
OPERATIONS["field"] = save_field


FIELDS["path"] = ("request", "path", text_value, False)


def status_value(text):
    from .core import loads

    value = loads(text)
    if type(value) is not int or not 100 <= value <= 599:
        raise Invalid("asserted status must be an integer from 100 through 599")
    return value


FIELDS["status"] = ("expect", "status", status_value, False)


FIELDS["state"] = ("expect", "state", text_value, True)


def matched_value(text):
    from .core import loads

    value = loads(text)
    if type(value) is not bool:
        raise Invalid("matched must be true or false")
    return value


FIELDS["matched"] = ("expect", "matched", matched_value, True)


FIELDS["rule"] = ("expect", "rule", text_value, True)


def json_value(text):
    from .core import loads

    return loads(text)


FIELDS["expect-body"] = ("expect", "body", json_value, True)


FIELDS["headers"] = ("request", "headers", json_value, True)


FIELDS["request-body"] = ("request", "body", json_value, True)


def insert_step(case, payload):
    index = payload.get("index")
    if case["steps"]:
        step_at(case, index)
    elif index != -1:
        raise Invalid("invalid draft insertion index")
    case["steps"].insert(index + 1, {"request": {}})


OPERATIONS["insert"] = insert_step


def rename_case(case, payload):
    value = payload.get("value")
    if not isinstance(value, str):
        raise Invalid("case name must be text")
    case["name"] = text_value(value)


OPERATIONS["rename"] = rename_case


def export_case(case, payload):
    if not draft_info(case, payload["environment"])["runnable"]:
        raise Invalid("draft needs a valid nonempty sequence of steps")
    return {"download": draft_text(case)}


OPERATIONS["export"] = export_case


def changed_steps(case, payload):
    original_source = payload.get("original_source")
    if not isinstance(original_source, str):
        raise Invalid("original case source must be JSON text")
    original = json_value(original_source)
    validate_case_structure(original)
    origins = payload.get("value")
    if not isinstance(origins, list) or len(origins) != len(case["steps"]):
        raise Invalid("draft origins must align with the steps")
    from .core import equal

    result = []
    for step, origin in zip(case["steps"], origins, strict=True):
        if origin is not None and (type(origin) is not int or not 0 <= origin < len(original["steps"])):
            raise Invalid("invalid draft origin")
        result.append(origin is None or not equal(step, original["steps"][origin]))
    return {"changed": result}


OPERATIONS["diff"] = changed_steps


def restore_case(case, payload):
    source = payload.get("original_source")
    if not isinstance(source, str):
        raise Invalid("original case source must be JSON text")
    original = json_value(source)
    validate_case_structure(original)
    return draft_info(original, payload["environment"])


OPERATIONS["restore"] = restore_case


def export_prefix(case, payload):
    end = payload.get("end")
    if type(end) is not int or not 1 <= end <= len(case["steps"]):
        raise Invalid("invalid prefix end")
    prefix = dict(case, steps=case["steps"][:end])
    return export_case(prefix, payload)


OPERATIONS["prefix"] = export_prefix


def export_suite(case, payload):
    source = payload.get("original_source")
    if not isinstance(source, str):
        raise Invalid("original case source must be JSON text")
    original = json_value(source)
    environment = payload["environment"]
    if not draft_info(original, environment)["runnable"] or not draft_info(case, environment)["runnable"]:
        raise Invalid("suite requires two valid nonempty cases")
    return {"download": draft_text([original, case])}


OPERATIONS["suite"] = export_suite
