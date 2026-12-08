"""Pure transformations for a local synthetic case draft."""
import copy
import json

from .core import Invalid, keys, validate_request
from .runner import validate_case_structure

OPERATIONS = {}


def draft_info(case):
    validate_case_structure(case, allow_empty=True)
    runnable = bool(case["steps"])
    for step in case["steps"]:
        try:
            validate_request(step["request"])
        except Invalid:
            runnable = False
    return {"source": draft_text(case), "runnable": runnable}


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


def change_draft(case, payload):
    keys(payload, {"case_source", "operation", "index", "value", "end", "original_source"}, "draft")
    validate_case_structure(case, allow_empty=True)
    operation = payload.get("operation")
    if operation == "open":
        return draft_info(case)
    if not isinstance(operation, str) or operation not in OPERATIONS:
        raise Invalid("invalid draft operation")
    result = OPERATIONS[operation](case, payload)
    return draft_info(case) if result is None else result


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
        validate_request(probe)


def text_value(text):
    if not text.strip():
        raise Invalid("draft field requires nonempty text")
    return text


FIELDS["method"] = ("request", "method", text_value, False)
OPERATIONS["field"] = save_field


FIELDS["path"] = ("request", "path", text_value, False)


