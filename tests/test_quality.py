import unittest
from noc import discover, incident_cards

class Quality(unittest.TestCase):
    def classify(self, eid, name, platform='mqtt', attrs=None):
        result=discover([{'entity_id':eid,'attributes':attrs or {}}],[{'entity_id':eid,'device_id':'d','platform':platform}],[{'id':'d','name':name}],[])
        return result[0]['section'] if result else None
    def test_host_prefix(self):
        self.assertEqual(self.classify('sensor.webserver_pi_cpu_temperature','Webserver Pi System Diagnostics'),'Server')
    def test_network(self):
        self.assertEqual(self.classify('sensor.webserver_pi_cloudflare_edge_tcp_latency','Webserver Pi Cloudflare Edge'),'Network')
    def test_docker(self):
        self.assertEqual(self.classify('sensor.webserver_pi_docker_cloudflared_running','Webserver Pi cloudflared'),'Docker')
    def test_portable_discovery(self):
        self.assertEqual(self.classify('sensor.endpoint_http_status','Generic Endpoint','github_traffic'), 'Webservices')
        self.assertEqual(self.classify('sensor.network_address','Heating','weishaupt_wtc_lan'), 'Network')
        self.assertEqual(self.classify('sensor.network_address','HAME Energy JPLS'), 'Network')
    def test_http(self):
        self.assertEqual(self.classify('sensor.webserver_pi_http_status','Webserver Pi'),'Webservices')
    def test_incident_limit(self):
        base={'entity_id':'sensor.x','problem_on':False,'connection_off':False,'http':False}
        self.assertEqual(incident_cards([base]),[])
        self.assertEqual(len(incident_cards([dict(base,http=True)])),1)
