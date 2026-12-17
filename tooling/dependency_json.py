"""One strict JSON invariant; callers own byte limits and document schemas."""
import json
import math


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def _constant(value):
    raise ValueError('Non-finite JSON number')


def _float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError('Non-finite JSON number')
    return number


def loads(value):
    if not isinstance(value, (str, bytes)):
        raise ValueError('JSON text required')
    text = value.decode('utf-8', errors='strict') if isinstance(value, bytes) else value
    return json.loads(text, object_pairs_hook=_pairs, parse_constant=_constant, parse_float=_float)
