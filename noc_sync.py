#!/usr/bin/env python3
"""Conservative reconciliation of an explicitly adopted NOC dashboard."""
import argparse
import fcntl
import getpass
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from noc import HA, discover, dashboard, apply, private_json
from noc_config import load_config, filter_items


def atomic_json(path, data):
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.noc-')
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(data, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def reconcile(ha, path, state_file, backup_dir, adopt=None, write=False, filters=None):
    existing = next((d for d in ha.call('lovelace/dashboards/list') if d.get('url_path') == path), None)
    if not existing or existing.get('mode') != 'storage':
        raise RuntimeError('Expected existing storage dashboard; refusing to create or edit other dashboards')
    current = ha.call('lovelace/config', url_path=path, force=True)
    if adopt is not None:
        if state_file.exists():
            raise RuntimeError('Already adopted; refusing to reset ownership baseline')
        expected = json.loads(adopt.read_text())
        if expected != current:
            raise RuntimeError('Preview and live configuration differ; refusing adoption')
        if write:
            private_json(state_file, {'path': path, 'config': current})
        return 'Adopted' if write else 'Adoption preview: configurations match'
    baseline = json.loads(state_file.read_text())
    if baseline['path'] != path or baseline['config'] != current:
        raise RuntimeError('Dashboard changed outside sync; refusing to overwrite manual edits')
    items = discover(ha.call('get_states'), ha.call('config/entity_registry/list'), ha.call('config/device_registry/list'), ha.call('config/area_registry/list'))
    items = filter_items(items, filters or {})
    if not items:
        raise RuntimeError('No matching entities; refusing to replace dashboard')
    desired = dashboard(items, path)
    print(f'Discovered: {len(items)} entities')
    if desired == current:
        return 'Unchanged: no dashboard write'
    if not write:
        return 'Changes detected: dry-run, no dashboard write'
    if ha.call('lovelace/config', url_path=path, force=True) != current:
        raise RuntimeError('Dashboard changed during discovery; refusing update')
    apply(ha, path, desired, True, backup_dir)
    atomic_json(state_file, {'path': path, 'config': desired})
    return 'Updated and verified'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--url', default=os.getenv('HA_URL', 'http://127.0.0.1:8123'))
    p.add_argument('--path', default='infrastructure-noc-preview')
    p.add_argument('--state-dir', type=Path, default=Path.home()/'.local/state/infrastructure-noc/sync')
    p.add_argument('--adopt', type=Path)
    p.add_argument('--config', type=Path)
    p.add_argument('--apply', action='store_true')
    a = p.parse_args()
    filters = load_config(a.config)
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)+', a.path):
        p.error('Invalid dashboard URL path')
    a.state_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    state = a.state_dir / (a.path+'.json')
    with open(a.state_dir/(a.path+'.lock'), 'a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        token = os.getenv('HA_TOKEN') or getpass.getpass('Home Assistant admin token: ')
        ha = HA(a.url, token)
        try:
            print(reconcile(ha, a.path, state, a.state_dir/'backups', a.adopt, a.apply, filters))
        finally:
            ha.close()

if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, ValueError, OSError, KeyError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        sys.exit(1)
