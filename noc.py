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

VERSION = '1.0.0'
SECTIONS = ('Server', 'Network', 'Webservices', 'Docker')
ICONS = {'Server':'mdi:server','Network':'mdi:lan','Webservices':'mdi:web','Docker':'mdi:docker','Incidents':'mdi:alert-circle-outline','Overview':'mdi:view-dashboard-outline'}
PATTERNS = {
    'Docker': r'\b(docker|containerd|containers?|podman|compose)\b',
    'Webservices': r'\b(http|https|ssl|tls|certificate|webservices?|webserver|websites?|uptime kuma|response time|status code)\b',
    'Network': r'\b(powerline|homeplug|dlan|wan|failover|unifi|fritzbox|fritz box|router|gateway|network|ethernet|wlan|wifi|wi fi|ping|packet loss|link rate|dns|latency|ipv6|ipv4)\b',
    'Server': r'\b(pironman|raspberry pi|raspberrypi|infrastructure|system monitor|windows2mqtt|bitcoin|cpu|processor|memory|ram|swap|disk|nvme|filesystem|systemd|load average|throttling|uptime)\b',
}
ALLOWED = {'sensor','binary_sensor','update'}

def words(value):
    return re.sub(r'[^a-z0-9]+',' ',str(value or '').lower()).strip()

def discover(states, entities, devices, areas):
    er = {x['entity_id']:x for x in entities}
    dr = {x['id']:x for x in devices}
    ar = {x['area_id']:x.get('name',x['area_id']) for x in areas}
    result = []
    for state in sorted(states, key=lambda x:x['entity_id']):
        eid = state['entity_id']; attrs = state.get('attributes',{})
        ent = er.get(eid,{})
        if eid.split('.')[0] not in ALLOWED or ent.get('disabled_by') or ent.get('hidden_by'):
            continue
        dev = dr.get(ent.get('device_id'),{})
        label = dev.get('name_by_user') or dev.get('name') or 'Unassigned'
        own = words(' '.join(str(v or '') for v in (eid,attrs.get('friendly_name'),ent.get('name'),ent.get('original_name'))))
        context = words(' '.join(str(v or '') for v in (label,dev.get('manufacturer'),dev.get('model'),ent.get('platform'))))
        platform = ent.get('platform', '')
        if platform in {'github_traffic', 'marketplace', 'weishaupt_wtc_lan'} or re.search(r'\b(hame energy|jpls|github traffic)\b', context):
            continue
        # Registry metric names are less affected by host-name prefixes.
        metric = words(ent.get('original_name') or ent.get('name') or '')
        combined = metric + ' ' + own
        section = None
        if re.search(r'\b(docker|containerd|podman)\b', combined + ' ' + context):
            section = 'Docker'
        elif re.search(r'\b(http status|http code|status code|response time|ssl|tls|certificate|https?)\b', combined):
            section = 'Webservices'
        elif re.search(r'\b(cloudflare edge|tcp latency|dns|wan|failover|ethernet|wlan|wifi|wi fi|ipv6|ipv4|packet loss|link rate|network gateway|network received|network sent)\b', combined + ' ' + context):
            section = 'Network'
        elif platform in {'pironman5','windows2mqtt','bitcoin_node_monitor','bitcoin_pi_node'} or re.search(r'\b(system diagnostics|filesystem|cpu|processor|memory|ram|swap|disk|nvme|systemd|load average|throttling|hardware health|pironman|agent watchdog)\b', combined + ' ' + context):
            section = 'Server'
        elif re.search(r'\b(cloudflared|websites?|webservices?|uptime kuma)\b', combined + ' ' + context) or re.search(r'\b[a-z0-9-]+\.(de|ch|com|net|org|io)\b', eid + ' ' + label):
            section = 'Webservices'
        else:
            # A host named Webserver is not itself an HTTP endpoint.
            clean_own = re.sub(r'\bwebserver\b', '', own)
            clean_context = re.sub(r'\bwebserver\b', '', context)
            section = next((k for k,p in PATTERNS.items() if re.search(p,clean_own)),None)
            if section is None:
                section = next((k for k,p in PATTERNS.items() if re.search(p,clean_context)),None)
        if not section:
            continue
        # No guessing that an arbitrary off binary sensor means failure.
        problem_on = eid.startswith('binary_sensor.') and attrs.get('device_class') in {'problem','safety'}
        connection_off = eid.startswith('binary_sensor.') and attrs.get('device_class') == 'connectivity'
        http = eid.startswith('sensor.') and bool(re.search(r'\b(http status|http code|status code)\b',own))
        result.append({'entity_id':eid,'section':section,'device':label,'device_id':ent.get('device_id') or eid,'area':ar.get(ent.get('area_id') or dev.get('area_id'),'Unassigned'),'problem_on':problem_on,'connection_off':connection_off,'http':http})
    return result

def entity_card(title, ids):
    return {'type':'entities','title':title,'show_header_toggle':False,'entities':ids}

def incident_cards(items):
    cards=[]
    for item in items:
        eid=item['entity_id']
        if not any(item[k] for k in ('problem_on','connection_off','http')):
            continue
        conditions=[{'condition':'state','entity':eid,'state':'unavailable'}]
        if item['problem_on']:
            conditions.append({'condition':'state','entity':eid,'state':'on'})
        if item['connection_off']:
            conditions.append({'condition':'state','entity':eid,'state':'off'})
        if item['http']:
            conditions.append({'condition':'numeric_state','entity':eid,'above':399})
        cards.append({'type':'conditional','conditions':[{'condition':'or','conditions':conditions}], 'card':entity_card('Attention required',[eid])})
    return cards

def dashboard(items, path="infrastructure-noc-preview"):
    active = [s for s in SECTIONS if any(i['section']==s for i in items)]
    views=[]
    def add(title,cards):
        views.append({'title':title,'path':title.lower(),'icon':ICONS[title],'cards':cards})
    add('Overview',[{'type':'markdown','content':'# Infrastructure NOC\nHome Assistant · Homelab · Webservices\n\n'+str(len(items))+' discovered entities. Refresh discovery after adding integrations. Live states are updated by Home Assistant.'}]+[{'type':'button','name':s,'icon':ICONS[s],'tap_action':{'action':'navigate','navigation_path':f'/{path}/{s.lower()}'}} for s in active]+[{'type':'button','name':'Incidents','icon':ICONS['Incidents'],'tap_action':{'action':'navigate','navigation_path':f'/{path}/incidents'}}])
    for section in active:
        groups=defaultdict(list)
        for item in items:
            if item['section']==section:
                groups[(item['area'],item['device'],item['device_id'] if item['device']!='Unassigned' else '')].append(item['entity_id'])
        cards=[]
        for (area,device,_),ids in sorted(groups.items()):
            for start in range(0,len(ids),20):
                cards.append(entity_card(f'{device} · {area}',ids[start:start+20]))
        add(section,cards)
    add('Incidents',[{'type':'markdown','content':'## Live incident indicators\nUnavailable monitored incident indicators, connectivity failures, problem/safety sensors and detected HTTP status codes above 399. Other unavailable metrics remain visible in their detail views. Empty space means no matching condition is currently active; this is not a full health guarantee.'}]+incident_cards(items))
    return {'title':'Infrastructure NOC','views':views}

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
