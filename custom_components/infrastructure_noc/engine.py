"""Pure discovery and dashboard generation shared with the standalone CLI."""
import re
from collections import defaultdict
from .intelligence import identify_intelligence
from .security import PROVIDER as FIREWALL_PROVIDER
from .intelligence_cards import intelligence_cards
from .incident_center import (
    prioritized_incident_cards,
    covered_powerline_problem_entities,
)

SECTIONS = ('Server', 'Network', 'Webservices', 'Docker', 'Security')
ICONS = {'Server':'mdi:server','Network':'mdi:lan','Webservices':'mdi:web','Docker':'mdi:docker','Incidents':'mdi:alert-circle-outline','Overview':'mdi:view-dashboard-outline'}
ICONS['Security'] = 'mdi:shield-search'

PATTERNS = {
    'Docker': r'\b(docker|containerd|containers?|podman|compose)\b',
    'Webservices': r'\b(http|https|ssl|tls|certificate|webservices?|webserver|websites?|response time|status code)\b',
    'Network': r'\b(powerline|homeplug|wan|failover|router|gateway|network|ethernet|wlan|wifi|wi fi|ping|packet loss|link rate|dns|latency|ipv6|ipv4)\b',
    'Server': r'\b(infrastructure|system monitor|system diagnostics|host|server|hardware health|cpu|processor|memory|ram|swap|disk|nvme|filesystem|systemd|load average|throttling|uptime)\b',
}
ALLOWED = {'sensor','binary_sensor','update'}

def words(value):
    return re.sub(r'[^a-z0-9]+',' ',str(value or '').lower()).strip()


def is_repository_statistic(metric):
    """Recognize repository audience statistics by metric identity.

    Do not exclude platforms, manufacturers or device names.
    Match complete metric names rather than arbitrary context.
    """

    return bool(re.fullmatch(
        r"(?:"
        r"clones|unique clones|unique cloners|"
        r"views|unique views|visitors|unique visitors|"
        r"repository stars|repository forks|"
        r"repository downloads"
        r")"
        r"(?: (?:last )?\d+ days?)?",
        metric,
    ))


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
        # Platform is metadata for user-configured filters, not a discovery rule.
        platform = ent.get('platform', '') or ''
        context = words(' '.join(str(v or '') for v in (label,dev.get('manufacturer'),dev.get('model'))))
        # Registry metric names are less affected by host-name prefixes.
        metric = words(ent.get('original_name') or ent.get('name') or '')
        combined = metric + ' ' + own
        intelligence = identify_intelligence(ent)

        # Explicit diagnostic identities take precedence.
        # Repository statistics must not become infrastructure
        # metrics merely because a repository name contains
        # infrastructure-related terminology.
        if intelligence is None and is_repository_statistic(metric):
            continue

        section = None
        wan_resilience = is_wan_resilience(own, context)
        if intelligence:
            section = (
                'Security'
                if intelligence['provider'] == FIREWALL_PROVIDER
                else 'Network'
                if intelligence['provider'] == 'powerline2mqtt'
                else 'Server'
            )
        elif wan_resilience:
            section = 'Network'
        elif re.fullmatch(
            r"containers? (?:cpu|processor|memory|ram)"
            r"(?: [a-z0-9]+)*",
            metric,
        ):
            # Explicit container resource metrics take
            # precedence over generic server metrics.
            section = 'Docker'
        elif re.search(r'\b(docker|containerd|podman)\b', combined + ' ' + context):
            section = 'Docker'
        elif re.search(r'\b(http status|http code|status code|response time|ssl|tls|certificate|https?)\b', combined):
            section = 'Webservices'
        elif re.search(r'\b(tcp latency|dns|wan|failover|ethernet|wlan|wifi|wi fi|ipv6|ipv4|packet loss|link rate|network gateway|network received|network sent)\b', combined + ' ' + context):
            section = 'Network'
        elif re.search(r'\b(system diagnostics|filesystem|cpu|processor|memory|ram|swap|disk|nvme|systemd|load average|throttling|hardware health|agent watchdog|system monitor|board temperature|host temperature|system temperature)\b', combined + ' ' + context):
            section = 'Server'
        elif re.search(r'\b(websites?|webservices?)\b', combined + ' ' + context) or re.search(r'\b[a-z0-9-]+\.(de|ch|com|net|org|io)\b', eid + ' ' + label):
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
        result.append({'entity_id':eid,'section':section,'device':label,'device_id':ent.get('device_id') or eid,'area':ar.get(ent.get('area_id') or dev.get('area_id'),'Unassigned'),'wan_resilience':wan_resilience,'problem_on':problem_on,'connection_off':connection_off,'http':http})
        result[-1]['platform'] = platform or ''
        # Preserve existing normalized platform/context filter semantics.
        result[-1]['context'] = words(context + ' ' + platform)
        if intelligence is not None:
            result[-1]['intelligence'] = intelligence
    return result

def is_wan_resilience(own, context):
    return bool(re.search(
        r"\b(network resilience|wan quality|wan history|"
        r"wan provider health|linux dual wan failover)\b",
        own + " " + context,
    ))


def wan_resilience_cards(items):
    groups = defaultdict(list)

    for item in items:
        if not item.get("wan_resilience"):
            continue

        key = (
            item["area"],
            item["device"],
            item["device_id"],
        )

        groups[key].append(item["entity_id"])

    if not groups:
        return []

    cards = [{
        "type": "markdown",
        "content": (
            "## WAN Resilience\n"
            "WAN state, quality, provider health "
            "and route-change SLA.\n\n"
            "Missing backup measurements remain unknown. "
            "Route-change duration is not total outage duration."
        ),
    }]

    for (area, device, _), ids in sorted(groups.items()):
        ids = sorted(set(ids))

        for start in range(0, len(ids), 20):
            cards.append(entity_card(
                f"{device} · {area}",
                ids[start:start + 20],
            ))

    return cards


def entity_card(title, ids):
    return {'type':'entities','title':title,'show_header_toggle':False,'entities':ids}

def incident_cards(items):
    cards=[]
    covered = covered_powerline_problem_entities(items)
    for item in items:
        eid=item['entity_id']
        if item.get('intelligence', {}).get(
            'provider'
        ) == FIREWALL_PROVIDER:
            continue
        if eid in covered:
            continue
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
    overview_cards = intelligence_cards(items)

    if overview_cards:
        views[0]["cards"][1:1] = overview_cards

        views[0]["cards"].insert(
            -1,
            {
                "type": "button",
                "name": "Intelligence",
                "icon": "mdi:brain",
                "tap_action": {
                    "action": "navigate",
                    "navigation_path": f"/{path}/intelligence",
                },
            },
        )

        views.append({
            "title": "Intelligence",
            "path": "intelligence",
            "icon": "mdi:brain",
            "cards": intelligence_cards(
                items, detail=True
            ),
        })

    for section in active:
        groups=defaultdict(list)
        for item in items:
            if item['section']==section:
                groups[(item['area'],item['device'],item['device_id'] if item['device']!='Unassigned' else '')].append(item['entity_id'])
        cards=[]
        for (area,device,_),ids in sorted(groups.items()):
            for start in range(0,len(ids),20):
                cards.append(entity_card(f'{device} · {area}',ids[start:start+20]))
        if section == 'Security':
            cards.insert(0, {
                'type': 'markdown',
                'content': (
                    '## Security Observability\n\n'
                    'Review selected firewall, SSH, Docker and '
                    'configuration baseline observations. '
                    'Unknown data is not healthy. '
                    'No findings does not certify host security. '
                    'No firewall rules are changed.'
                ),
            })
        add(section,cards)
    wan_cards = wan_resilience_cards(items)

    if wan_cards:
        views.append({
            "title": "WAN Resilience",
            "path": "wan-resilience",
            "icon": "mdi:wan",
            "cards": wan_cards,
        })

        views[0]["cards"].insert(-1, {
            "type": "button",
            "name": "WAN Resilience",
            "icon": "mdi:wan",
            "tap_action": {
                "action": "navigate",
                "navigation_path": f"/{path}/wan-resilience",
            },
        })

    priority_cards = prioritized_incident_cards(items)

    add('Incidents',[{'type':'markdown','content':'## Live incident indicators\nUnavailable monitored incident indicators, connectivity failures, problem/safety sensors and detected HTTP status codes above 399. Other unavailable metrics remain visible in their detail views. Empty space means no matching condition is currently active; this is not a full health guarantee.'}]+priority_cards+incident_cards(items))
    return {'title':'Infrastructure NOC','views':views}
