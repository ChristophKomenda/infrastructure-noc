"""Pure filter validation and application."""
from fnmatch import fnmatchcase

KEYS = {'include_entities', 'exclude_entities', 'include_sections', 'exclude_sections'}
SECTIONS = {'Server', 'Network', 'Webservices', 'Docker', 'Security'}


def validate_config(data):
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
