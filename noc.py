#!/usr/bin/env python3
"""Passive Home Assistant infrastructure dashboard generator."""
import argparse
import getpass
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from noc_config import load_config, filter_items
from urllib.parse import urlsplit, urlunsplit

VERSION = '1.2.0-beta.1'
from custom_components.infrastructure_noc.engine import (
    SECTIONS, ICONS, PATTERNS, ALLOWED, words, discover, entity_card, incident_cards, dashboard,
)

def ws_url(url):
    p=urlsplit(url)
    if p.scheme not in ('http','https') or not p.hostname or p.username or p.password or p.query or p.fragment:
        raise ValueError('Provide a plain HTTP(S) Home Assistant base URL.')
    return urlunsplit(('wss' if p.scheme=='https' else 'ws',p.netloc,p.path.rstrip('/')+'/api/websocket','',''))

class APIError(RuntimeError):
    def __init__(self,error):
        self.code=error.get('code','unknown_error')
        super().__init__(f"Home Assistant API error: {self.code}: {error.get('message','')}")

class HA:
    def __init__(self,url,token):
        from websocket import create_connection
        self.ws=create_connection(ws_url(url),timeout=30)
        self.counter=0
        try:
            if self.recv().get('type')!='auth_required': raise RuntimeError('Unexpected authentication response')
            self.ws.send(json.dumps({'type':'auth','access_token':token}))
            if self.recv().get('type')!='auth_ok': raise RuntimeError('Authentication failed')
        except BaseException:
            self.ws.close(); raise
    def recv(self): return json.loads(self.ws.recv())
    def call(self,kind,**kwargs):
        self.counter+=1
        self.ws.send(json.dumps({'id':self.counter,'type':kind,**kwargs}))
        while True:
            msg=self.recv()
            if msg.get('id')==self.counter and msg.get('type')=='result':
                if not msg.get('success'): raise APIError(msg.get('error',{}))
                return msg.get('result')
    def close(self): self.ws.close()

def private_json(path,data):
    path=Path(path).expanduser()
    path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as stream: json.dump(data,stream,indent=2); stream.write('\n')
    return path

def apply(ha,path,config,replace,backup_dir):
    existing=next((x for x in ha.call('lovelace/dashboards/list') if x.get('url_path')==path),None)
    if existing:
        if existing.get('mode')!='storage': raise RuntimeError('Refusing to edit a non-storage dashboard')
        if not replace: raise RuntimeError('Dashboard exists. Use --replace only after reviewing the preview.')
        old=ha.call('lovelace/config',url_path=path,force=True)
        stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        backup=private_json(Path(backup_dir)/f'{path}-{stamp}.json',{'url_path':path,'config':old})
        print(f'Backup: {backup}')
    else:
        ha.call('lovelace/dashboards/create',url_path=path,title='Infrastructure NOC',icon='mdi:monitor-dashboard',show_in_sidebar=True,require_admin=True)
    ha.call('lovelace/config/save',url_path=path,config=config)
    saved=ha.call('lovelace/config',url_path=path,force=True)
    if saved!=config: raise RuntimeError('Saved configuration differs from requested configuration; inspect manually.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--version',action='version',version=VERSION)
    p.add_argument('--url',default=os.getenv('HA_URL','http://127.0.0.1:8123'))
    p.add_argument('--path',default='infrastructure-noc-preview')
    p.add_argument('--config',type=Path,help='Optional discovery filter JSON')
    p.add_argument('--apply',action='store_true',help='Write to Home Assistant (default is read-only)')
    p.add_argument('--replace',action='store_true')
    p.add_argument('--output',type=Path,help='Save generated dashboard JSON locally (new file only)')
    p.add_argument('--backup-dir',default=str(Path.home()/'.local/state/infrastructure-noc/backups'))
    p.add_argument('--restore',type=Path,help='Restore a dashboard backup; requires --apply --replace and matching --path')
    args=p.parse_args()
    filters=load_config(args.config)
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)+',args.path): p.error('Invalid dashboard URL path')
    if args.restore and not (args.apply and args.replace): p.error('--restore requires --apply --replace')
    if args.replace and not args.apply: p.error('--replace requires --apply')
    token=os.getenv('HA_TOKEN') or getpass.getpass('Home Assistant admin token: ')
    ha=HA(args.url,token)
    try:
        if args.restore:
            data=json.loads(args.restore.read_text())
            if data['url_path']!=args.path: raise RuntimeError('Backup path mismatch')
            config=data['config']
        else:
            items=discover(ha.call('get_states'),ha.call('config/entity_registry/list'),ha.call('config/device_registry/list'),ha.call('config/area_registry/list'))
            items=filter_items(items,filters)
            config=dashboard(items,args.path)
            print('Discovered:',len(items),'entities')
            for s in SECTIONS: print(f'{s}: {sum(i["section"]==s for i in items)}')
            if args.apply and not items: raise RuntimeError('No matching infrastructure entities found; refusing to write empty dashboard')
        if args.output: print('Preview:',private_json(args.output,config))
        if args.apply:
            apply(ha,args.path,config,args.replace,args.backup_dir)
            print(f'Verified: {args.url.rstrip("/")}/{args.path}/overview')
        else: print('Dry-run: no Home Assistant changes made.')
    finally: ha.close()

if __name__=='__main__':
    try: main()
    except (RuntimeError,ValueError,OSError,KeyError) as exc:
        print(f'ERROR: {exc}',file=sys.stderr); sys.exit(1)
