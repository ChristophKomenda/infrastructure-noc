import unittest
from noc import discover, incident_cards
from custom_components.infrastructure_noc.filters import filter_items

class Quality(unittest.TestCase):
    def classify(self, eid, name, platform='mqtt', attrs=None, metric=None, manufacturer=None):
        result=discover([{'entity_id':eid,'attributes':attrs or {}}],[{'entity_id':eid,'device_id':'d','platform':platform,'original_name':metric}],[{'id':'d','name':name,'manufacturer':manufacturer}],[])
        return result[0]['section'] if result else None
    def test_host_prefix(self):
        self.assertEqual(self.classify('sensor.webserver_pi_cpu_temperature','Webserver Pi System Diagnostics'),'Server')
    def test_network(self):
        self.assertEqual(self.classify('sensor.webserver_pi_cloudflare_edge_tcp_latency','Webserver Pi Cloudflare Edge'),'Network')
    def test_docker(self):
        self.assertEqual(self.classify('sensor.webserver_pi_docker_cloudflared_running','Webserver Pi cloudflared'),'Docker')
    def test_previous_platform_exclusions_removed(self):
        for platform in ('github_traffic', 'marketplace', 'weishaupt_wtc_lan', 'mqtt', 'unrelated'):
            with self.subTest(platform=platform):
                self.assertEqual(self.classify('sensor.network_address','Heating',platform), 'Network')
                self.assertEqual(self.classify('sensor.cpu_temperature','Device',platform), 'Server')

    def test_previous_context_exclusions_removed(self):
        for name in ('HAME Energy JPLS', 'GitHub Traffic', 'Heating', 'Generic device'):
            with self.subTest(name=name):
                self.assertEqual(self.classify('sensor.network_address',name), 'Network')
                self.assertEqual(self.classify('sensor.cpu_temperature',name), 'Server')

    def test_platform_only_does_not_classify(self):
        for platform in ('pironman5','windows2mqtt','bitcoin_node_monitor','bitcoin_pi_node','docker','network','mqtt'):
            with self.subTest(platform=platform):
                self.assertIsNone(self.classify('sensor.example_temperature','Generic device',platform))

    def test_vendor_only_does_not_classify(self):
        for name in ('Pironman 5','Raspberry Pi','Uptime Kuma','UniFi','FRITZ!Box','Cloudflared','Bitcoin'):
            with self.subTest(name=name):
                self.assertIsNone(self.classify('sensor.example_value',name))
                self.assertIsNone(self.classify('sensor.example_value','Generic device',manufacturer=name))

    def test_metric_vendor_neutral(self):
        for name in ('Pironman 5','Unknown vendor','Generic device'):
            with self.subTest(name=name):
                self.assertEqual(self.classify('sensor.board_temperature',name), 'Server')
                self.assertEqual(self.classify('sensor.host_uptime',name), 'Server')
                self.assertEqual(self.classify('sensor.tcp_latency',name), 'Network')
                self.assertEqual(self.classify('sensor.http_status',name), 'Webservices')

    def test_repository_statistics_are_not_runtime_metrics(self):
        for platform in ('github_traffic', 'custom_statistics', 'mqtt'):
            for metric in ('Views', 'Unique clones', 'Unique visitors last 14 days', 'Repository stars'):
                with self.subTest(platform=platform, metric=metric):
                    self.assertIsNone(self.classify('sensor.docker_repository_stats','Docker Infrastructure',platform,metric=metric))
            self.assertEqual(self.classify('sensor.docker_container_views','Docker Infrastructure',platform,metric='Container views'), 'Docker')

    def test_container_metric_precedence(self):
        self.assertEqual(self.classify('sensor.resource_memory','Server',metric='Container memory usage'), 'Docker')
        self.assertEqual(self.classify('sensor.resource_memory','Server',metric='Memory usage'), 'Server')

    def test_explicit_user_filters_replace_personal_exclusions(self):
        ids = ('sensor.network_address','sensor.cpu_temperature')
        states = [{'entity_id':eid} for eid in ids]
        registry = [{'entity_id':eid,'device_id':'d','platform':'weishaupt_wtc_lan'} for eid in ids]
        items = discover(states, registry, [{'id':'d','name':'HAME Energy JPLS'}], [])
        self.assertEqual({i['entity_id'] for i in items}, set(ids))
        self.assertEqual(filter_items(items, {}), items)
        self.assertEqual([i['entity_id'] for i in filter_items(items, {'exclude_entities':['sensor.network_*']})], ['sensor.cpu_temperature'])
        self.assertEqual([i['entity_id'] for i in filter_items(items, {'include_sections':['Network']})], ['sensor.network_address'])
        self.assertEqual(filter_items(items, {'include_sections':['Network'], 'exclude_sections':['Network']}), [])

    def test_http(self):
        self.assertEqual(self.classify('sensor.webserver_pi_http_status','Webserver Pi'),'Webservices')
    def test_incident_limit(self):
        base={'entity_id':'sensor.x','problem_on':False,'connection_off':False,'http':False}
        self.assertEqual(incident_cards([base]),[])
        self.assertEqual(len(incident_cards([dict(base,http=True)])),1)
