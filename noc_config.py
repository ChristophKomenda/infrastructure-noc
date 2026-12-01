"""Strict optional discovery filters. No secrets belong in this file."""
import json
import os
from fnmatch import fnmatchcase
from pathlib import Path

KEYS = {'include_entities', 'exclude_entities', 'include_sections', 'exclude_sections'}
SECTIONS = {'Server', 'Network', 'Webservices', 'Docker'}


def load_config(path=None):
    if path is None:
        path = os.getenv('NOC_CONFIG')
    if path is None:
        local = Path(__file__).with_name('config.local.json')
        if not local.exists():
            return {}
        path = local
    data = json.loads(Path(path).expanduser().read_text())
    if not isinstance(data, dict) or set(data) - KEYS:
        raise ValueError('Unknown discovery configuration keys')
    for key, values in data.items():
        if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
            raise ValueError(f'{key} must be a list of non-empty strings')
        if key.endswith('sections') and set(values) - SECTIONS:
            raise ValueError(f'Unknown section in {key}')
    return data


def filter_items(items, config):
    def matches(eid, patterns):
        return any(fnmatchcase(eid, p) for p in patterns)
    return [i for i in items if
            (not config.get('include_entities') or matches(i['entity_id'], config['include_entities']))
            and not matches(i['entity_id'], config.get('exclude_entities', []))
            and (not config.get('include_sections') or i['section'] in config['include_sections'])
            and i['section'] not in config.get('exclude_sections', [])]
