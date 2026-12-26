"""Intent file: the design's claimed features in words (plan 007 D1). Nothing is measured."""

import re
from pathlib import Path

import pytest

from caxgauge.intent import load_intent


def _file(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "part.intent.json"
    path.write_text(text, encoding="utf-8")
    return path


def _error(path: Path) -> str:
    with pytest.raises(ValueError, match=re.escape(path.name)) as caught:
        load_intent(path)
    # One error type: not pydantic's or json's own ValueError subclasses.
    assert type(caught.value) is ValueError
    message = str(caught.value)
    assert "errors.pydantic.dev" not in message
    return message


def test_a_valid_file_loads_its_features_in_order(tmp_path: Path):
    path = _file(
        tmp_path,
        '{"features": [{"name": "barrel bore", "kind": "hole", "where": "clamp", '
        '"size": "20.6 mm", "note": "through, Ø"}, {"name": "clamp gap"}]}',
    )
    bore, gap = load_intent(path).features
    assert (bore.name, bore.kind, bore.where, bore.size, bore.note) == (
        "barrel bore",
        "hole",
        "clamp",
        "20.6 mm",
        "through, Ø",
    )
    assert (gap.name, gap.kind, gap.where, gap.size, gap.note) == ("clamp gap", "", "", "", "")


@pytest.mark.parametrize(
    ("text", "named"),
    [
        ('{"features": [{"kind": "hole"}]}', "features.0.name"),
        ('{"features": [], "title": "x"}', "title"),
        ('{"featurs": []}', "featurs"),  # a typo at the top level is named, not only "missing"
        ('{"features": [{"name": "a", "colour": "red"}]}', "features.0.colour"),
        ('{"features": [{"name": "a", "size": 20.6}]}', "features.0.size"),
        ('{"features": [{"name": 1}]}', "features.0.name"),
        ('{"features": [{"name": "a", "note": null}]}', "features.0.note"),
        ('{"features": {"name": "a"}}', "features"),
        ("[]", "object"),
        ('{"features": [', "JSON"),
        ('{"features": []}', "features"),  # a file that claims nothing is a mistake
        ('{"features": [{"name": ""}]}', "features.0.name"),
        # A second key must not silently replace the first (D1: nothing dropped).
        ('{"features": [{"name": "a"}], "features": []}', "duplicate"),
        ('{"features": [{"name": "a", "name": "b"}]}', "duplicate"),
        ('{"features": [{"name": "\\ud800"}]}', "Unicode"),  # breaks report.html
        ("[" * 100_000 + "]" * 100_000, "JSON"),
        ('{"features": [{"name": "a", "size": ' + "1" * 5000 + "}]}", "JSON"),
    ],
)
def test_a_malformed_file_raises_value_error_naming_the_problem(
    tmp_path: Path, text: str, named: str
):
    assert named in _error(_file(tmp_path, text))


def test_an_unreadable_file_raises_the_same_error_type(tmp_path: Path):
    _error(tmp_path / "missing.intent.json")
    binary = tmp_path / "binary.intent.json"
    binary.write_bytes(b"\xff\xfe\x00")
    _error(binary)
