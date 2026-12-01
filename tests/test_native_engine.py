import json
import unittest
from pathlib import Path
import noc
from custom_components.infrastructure_noc import engine, filters

class NativeEngineTests(unittest.TestCase):
    def test_shared_engine(self):
        self.assertIs(noc.discover, engine.discover)
        self.assertIs(noc.dashboard, engine.dashboard)
    def test_empty_dashboard(self):
        self.assertEqual([v['title'] for v in engine.dashboard([])['views']], ['Overview','Incidents'])
    def test_manifest(self):
        p = Path(__file__).resolve().parents[1]
        manifest = json.loads((p/'custom_components/infrastructure_noc/manifest.json').read_text())
        self.assertEqual(manifest['version'], noc.VERSION)
        self.assertTrue(manifest['config_flow'])
        self.assertEqual(manifest['domain'], 'infrastructure_noc')
    def test_filter_sections(self):
        self.assertEqual(filters.validate_config({'include_sections':['Server']}), {'include_sections':['Server']})
        with self.assertRaises(ValueError):
            filters.validate_config({'include_sections':['Invalid']})
