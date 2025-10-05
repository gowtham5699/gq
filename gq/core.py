import json
import re

def eval_query(query: str, data):
    """
    Evaluate a simple query with dot navigation and array indexing.
    Example: .foo.bar[0]
    
    Support:
        - .foo.bar
        - .foo[0]
        - .items[]
        - pipes: .users[] | .name
    """

    stages = [q.strip() for q in query.split('|')]
    current = data

    for stage in stages:
        current = apply_stage(stage, current)
    return current

def apply_stage(stage, data):
    """
    Handles one stage like:
        .foo.bar
        .items[]
        .users[0]
    """

    if stage.startswith("select(") and stage.endswith(")"):
        expr = stage[len("select("):-1].strip()
        return _apply_select(expr, data)

    if stage.startswith('.'):
        stage = stage[1:]
    
    
    parts = stage.split('.')
    current = data

    for part in parts:
        if not part:
            continue

        # Handle array iteration: items[]
        if part.endswith('[]'):
            key = part[:-2]
            current = _iterate(key, current)
            continue

        # Handle array index: items[0]
        match = re.match(r'(\w+)(\[(\d+)\])?$', part)
        if not match:
            raise ValueError(f"Invalid query part: {part}")
        
        key, _, idx = match.groups()

        current = _get_value(current, key)

        if idx is not None:
            current = current[int(idx)]

    if isinstance(current, list) and len(current) == 1:
        return current[0]

    return current

def _get_value(data, key):
    if isinstance(data, dict):
        return data[key]
    elif isinstance(data, list):
        results = []
        for item in data:
            if isinstance(item, dict) and key in item:
                results.append(item[key])
        return results
    else:
        raise TypeError(f"Cannot get key {key} from {type(data)}")

def _iterate(key, data):
    """
    Example:
    data = {"users": [{"name": "Alice"}, {"name": "Bob"}]}
    key = "users" -> returns [{"name": "Alice"}, {"name": "Bob"}]
    """

    val = _get_value(data, key)

    if not isinstance(val, list):
        raise TypeError(f"Expected list for {key}[], got{type(val)}")
    
    # flatten if list of lists
    flattened = []
    for item in val:
        if isinstance(item, list):
            flattened.extend(item)
        else:
            flattened.append(item)
    return flattened

def _apply_select(expr, data):
    """
    expr examples:
        .id == 2
        .name == "Aice"
    data should be a list of dicts.
    """

    if not isinstance(data, list):
        raise TypeError("select() must be used on a list, got: {}".format(type(data)))
    
    #Split on ==
    if "==" not in expr:
        raise ValueError(f"Invalid select expression: {expr}")
    
    left, right = expr.split("==", 1)
    left = left.strip()
    right = right.strip()

    if left.startswith('.'):
        left = left[1:]
        
    # Convert right value to int if numeric, else strip quotes
    if right.startswith('"') and right.endswith('"'):
        right_value = right[1:-1]
    elif right.isdigit():
        right_value = int(right)
    else:
        right_value = right

    results = []

    for item in data:
        if not isinstance(item, dict):
            continue
        value = item
        for key in left.split('.'):
            if not key:
                continue
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                value = None
                break

        if value == right_value:
            results.append(item)
        
    return results





    