"""Bounded callers use strict JSON: no duplicate keys or nonfinite numbers."""
import json,math

class InvalidJSON(ValueError):pass

def unique(pairs):
    result={}
    for key,value in pairs:
        if key in result:raise InvalidJSON('duplicate JSON key')
        result[key]=value
    return result

def finite_float(text):
    value=float(text)
    if not math.isfinite(value):raise InvalidJSON('nonfinite decoded number')
    return value

def loads(raw):
    return json.loads(raw,object_pairs_hook=unique,parse_float=finite_float,
        parse_constant=lambda _:(_ for _ in ()).throw(InvalidJSON('nonfinite numeric constant')))

def finite_number(value):
    return type(value) in (int,float) and (type(value) is int or math.isfinite(value))
