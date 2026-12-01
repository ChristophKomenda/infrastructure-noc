import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from noc import dashboard, discover
from noc_sync import reconcile

class SyncTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name); self.state=self.root/'state.json'
        self.path='my-noc'; self.states=[{'entity_id':'sensor.pi_cpu_temperature'}]
        self.current=dashboard(discover(self.states,[],[],[]),self.path)
        self.ha=Mock(); self.ha.call.side_effect=self.api
    def api(self, kind, **kw):
        return {'lovelace/dashboards/list':[{'url_path':self.path,'mode':'storage'}], 'lovelace/config':self.current,'get_states':self.states,'config/entity_registry/list':[],'config/device_registry/list':[],'config/area_registry/list':[]}[kind]
    def run_sync(self, **kw):
        return reconcile(self.ha,self.path,self.state,self.root/'backups',**kw)
    def adopt(self):
        p=self.root/'preview.json'; p.write_text(json.dumps(self.current)); self.run_sync(adopt=p,write=True)
    def test_adopt(self):
        self.adopt(); self.assertTrue(self.state.exists())
    def test_adopt_mismatch(self):
        p=self.root/'preview.json'; p.write_text('{}')
        with self.assertRaises(RuntimeError): self.run_sync(adopt=p,write=True)
        self.assertFalse(self.state.exists())
    @patch('noc_sync.apply')
    def test_no_change(self, apply):
        self.adopt(); self.assertIn('Unchanged',self.run_sync(write=True)); apply.assert_not_called()
    @patch('noc_sync.apply')
    def test_manual_edit(self, apply):
        self.adopt(); self.current={'views':[]}
        with self.assertRaises(RuntimeError): self.run_sync(write=True)
        apply.assert_not_called()
    @patch('noc_sync.apply')
    def test_dry_run(self, apply):
        self.adopt(); self.states.append({'entity_id':'sensor.docker_status'})
        self.assertIn('dry-run', self.run_sync()); apply.assert_not_called()
    @patch('noc_sync.apply')
    def test_update(self, apply):
        self.adopt(); self.states.append({'entity_id':'sensor.docker_status'})
        self.assertIn('Updated', self.run_sync(write=True)); apply.assert_called_once()
        self.assertEqual(json.loads(self.state.read_text())['config'], dashboard(discover(self.states,[],[],[]),self.path))
    @patch('noc_sync.apply')
    def test_empty(self, apply):
        self.adopt(); self.states=[]
        with self.assertRaises(RuntimeError): self.run_sync(write=True)
        apply.assert_not_called()
