import json
import pytest
from gq.core import eval_query

sample_data = {
    "foo": {
        "bar": [10, 20, 30],
        "baz": {"nested": "hello"}
    },
    "users": [
        {"id": 1, "name": "Alice"},
        {"id": 2, "name": "Bob"}
    ]
}

def test_simple_field():
    assert eval_query(".foo", sample_data) == sample_data["foo"]

def test_nested_field():
    assert eval_query(".foo.baz.nested", sample_data) == "hello"

def test_array_index():
    assert eval_query(".foo.bar[1]", sample_data) == 20

def test_array_in_object():
    assert eval_query(".users[0].name", sample_data) == "Alice"

def test_invalid_query():
    with pytest.raises(ValueError):
        eval_query(".foo[abc]", sample_data)

def test_array_iteration():
    assert eval_query(".users[]", sample_data) == sample_data["users"]

def test_pipe_and_field():
    result = eval_query(".users[] | .name", sample_data)
    # Should produce a list of names
    assert result == ["Alice", "Bob"]

def test_nested_iteration():
    data = {
        "groups": [
            {
                "name": "devs",
                "members": [
                    {"email": "a@x.com"},
                    {"email": "b@x.com"}
                ]
            },
            {
                "name": "qa",
                "members": [
                    {"email": "c@x.com"}
                ]
            }
        ]
    }
    result = eval_query(".groups[].members[] | .email", data)
    assert result == ["a@x.com", "b@x.com", "c@x.com"]

def test_select_simple():
    data = {
        "users": [
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"}
        ]
    }
    result = eval_query(".users[] | select(.id == 2)", data)
    assert result == [{"id": 2, "name": "Bob"}]


def test_select_then_field():
    data = {
        "users": [
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"}
        ]
    }
    result = eval_query(".users[] | select(.name == \"Alice\") | .id", data)
    assert result == 1