"""Source messages double as the English fallback. Machine keys never change."""

import json
import os
import re
from functools import lru_cache
from pathlib import Path

LOCALES = Path(__file__).resolve().parents[1] / "configs/locale"


@lru_cache
def catalog(code):
    if not re.fullmatch("[a-z]{2}(-[A-Z]{2})?", code):
        return {}
    for name in dict.fromkeys([code, code.split("-")[0]]):
        path = LOCALES / (name + ".json")
        if path.is_file() and not path.is_symlink():
            data = json.loads(path.read_text())
            if isinstance(data, dict) and all(isinstance(t, str) for t in data.values()):
                return data
    return {}


def tr(text):
    code = os.getenv("MILK_LANG", os.getenv("LANG", "en")).split(".")[0].replace("_", "-")
    if code == "pt":
        code = "pt-BR"
    return catalog(code).get(text, text)
