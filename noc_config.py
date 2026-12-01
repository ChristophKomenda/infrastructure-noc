"""Strict optional discovery filters. No secrets belong in this file."""
import json
import os
from fnmatch import fnmatchcase
from pathlib import Path

from custom_components.infrastructure_noc.filters import validate_config, filter_items, KEYS, SECTIONS

def load_config(path=None):
    if path is None:
        path = os.getenv('NOC_CONFIG')
    if path is None:
        local = Path(__file__).with_name('config.local.json')
        if not local.exists():
            return {}
        path = local
    data = json.loads(Path(path).expanduser().read_text())
    return validate_config(data)
