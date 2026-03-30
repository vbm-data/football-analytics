from __future__ import annotations


def get_nested(d: dict, *keys, default=None):
    current = d
    for key in keys:
        if current is None:
            return default
        if isinstance(current, dict):
            current = current.get(key)
        else:
            return default
    return current if current is not None else default


def get_location_value(location, index):
    if isinstance(location, list) and len(location) > index:
        return location[index]
    return None