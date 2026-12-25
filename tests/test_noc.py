import unittest
from unittest.mock import Mock
from tempfile import TemporaryDirectory
from pathlib import Path
import json
from noc import discover, dashboard, apply, ws_url, private_json

class NOC(unittest.TestCase):
    def test_discovery(self):
        states=[{'entity_id':x,'attributes':a} for x,a in [('sensor.pi_cpu_temperature',{}),('sensor.container_status',{}),('sensor.website_http_status',{}),('binary_sensor.wan_online',{'device_class':'connectivity'}),('sensor.kitchen_temperature',{}),('switch.docker',{}),('sensor.pi_memory',{})]]
        registry=[{'entity_id':'sensor.pi_cpu_temperature','device_id':'pi'},{'entity_id':'sensor.pi_memory','disabled_by':'user'}]
        found=discover(states,registry,[{'id':'pi','name':'Host','area_id':'a'}],[{'area_id':'a','name':'Office'}])
        self.assertEqual(len(found),4)
        self.assertEqual({i['section'] for i in found},{'Server','Network','Webservices','Docker'})
        self.assertEqual(next(i for i in found if i['entity_id']=='sensor.pi_cpu_temperature')['area'],'Office')
        self.assertTrue(next(i for i in found if i['entity_id']=='binary_sensor.wan_online')['connection_off'])
        self.assertTrue(next(i for i in found if i['entity_id']=='sensor.website_http_status')['http'])
        self.assertEqual(len(dashboard(found)['views']),6)
        self.assertEqual(len(dashboard([])['views']),2)
    def test_context_discovery(self):
        found=discover([{'entity_id':'sensor.example_temperature'}],[{'entity_id':'sensor.example_temperature','device_id':'p'}],[{'id':'p','name':'System diagnostics'}],[])
        self.assertEqual(found[0]['section'],'Server')
    def test_nav(self):
        self.assertEqual(dashboard([], 'my-noc')['views'][0]['cards'][-1]['tap_action']['navigation_path'],'/my-noc/incidents')
    def test_ws(self):
        self.assertEqual(ws_url('https://example.com/'),'wss://example.com/api/websocket')
        with self.assertRaises(ValueError): ws_url('https://user:pass@example.com')
    def test_no_overwrite(self):
        ha=Mock(); ha.call.return_value=[{'url_path':'my-noc','mode':'storage'}]
        with self.assertRaises(RuntimeError): apply(ha,'my-noc',{},False,'/tmp')
        self.assertEqual(ha.call.call_count,1)
    def test_backup_before_replace(self):
        ha=Mock(); config=dashboard([]); old={'views':[]}
        ha.call.side_effect=[[{'url_path':'my-noc','mode':'storage'}],old,None,config]
        with TemporaryDirectory() as d:
            apply(ha,'my-noc',config,True,d)
            backup=json.loads(next(Path(d).glob('*.json')).read_text())
            self.assertEqual(backup['config'],old)
        self.assertEqual(ha.call.call_args_list[2].args[0],'lovelace/config/save')
    def test_create(self):
        ha=Mock(); config=dashboard([]); ha.call.side_effect=[[],{},None,config]
        apply(ha,'my-noc',config,False,'/tmp')
        self.assertTrue(ha.call.call_args_list[1].kwargs['require_admin'])
    def test_yaml_refused(self):
        ha=Mock(); ha.call.return_value=[{'url_path':'my-noc','mode':'yaml'}]
        with self.assertRaises(RuntimeError): apply(ha,'my-noc',{},True,'/tmp')
    def test_private_export(self):
        with TemporaryDirectory() as d:
            p=private_json(Path(d)/'data.json',{})
            self.assertEqual(p.stat().st_mode & 0o777,0o600)
            with self.assertRaises(FileExistsError): private_json(p,{})
if __name__=='__main__': unittest.main()
