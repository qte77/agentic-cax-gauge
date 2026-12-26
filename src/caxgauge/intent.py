"""The intent file: what the design claims the part has, in words (plan 007 D1).

The report lists these claims beside the renders for the human. They are never parsed into
geometry and never checked, so every value is a string.
"""

import json
from pathlib import Path

from pydantic import BaseModel, ConfigDict, StrictStr, ValidationError


class Feature(BaseModel):
    """One claimed feature; only `name` is required."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    name: StrictStr
    kind: StrictStr = ""
    where: StrictStr = ""
    size: StrictStr = ""
    note: StrictStr = ""


class Intent(BaseModel):
    """The claimed features of one part."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    features: tuple[Feature, ...]


def load_intent(path: Path) -> Intent:
    """Read and validate an intent file.

    Raises:
        ValueError: the file can't be read, is not JSON, or does not have the D1 shape.
    """
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError) as error:
        msg = f"{path}: can't read the intent file: {error}"
        raise ValueError(msg) from error
    except json.JSONDecodeError as error:
        msg = f"{path}: not valid JSON: {error}"
        raise ValueError(msg) from error
    if not isinstance(data, dict):
        msg = f"{path}: the top level must be a JSON object"
        raise ValueError(msg)
    try:
        return Intent.model_validate(data)
    except ValidationError as error:
        # All of them: a misspelt `features` is both a missing key and an unknown one.
        problems = "; ".join(
            f"{'.'.join(str(part) for part in e['loc'])}: {e['msg']}" for e in error.errors()
        )
        msg = f"{path}: {problems}"
        raise ValueError(msg) from error
