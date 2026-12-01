import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from noc_config import filter_items, load_config
import test_noc_sync
from unittest.mock import patch

class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.items = [{'entity_id':'sensor.pi_cpu','section':'Server'}, {'entity_id':'sensor.docker_status','section':'Docker'}]
    def test_default(self):
        self.assertEqual(filter_items(self.items, {}), self.items)
    def test_include(self):
        self.assertEqual(filter_items(self.items, {'include_entities':['sensor.pi_*']}), self.items[:1])
    def test_exclude_wins(self):
        self.assertEqual(filter_items(self.items, {'include_entities':['sensor.*'],'exclude_entities':['sensor.pi_*']}), self.items[1:])
    def test_section(self):
        self.assertEqual(filter_items(self.items, {'include_sections':['Server'],'exclude_sections':['Server']}), [])
    def test_invalid(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'config.json'
            for value in ({'typo':[]},{'include_entities':'*'},{'exclude_sections':['Wrong']},[]):
                p.write_text(json.dumps(value))
                with self.assertRaises(ValueError): load_config(p)
    def test_explicit_missing(self):
        with TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError): load_config(Path(d)/'missing.json')

class FilterSyncTests(unittest.TestCase):
    @patch('noc_sync.apply')
    def test_filter_empty(self, apply):
        fixture=test_noc_sync.SyncTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        fixture.adopt()
        with self.assertRaises(RuntimeError): fixture.run_sync(write=True,filters={'exclude_entities':['*']})
        apply.assert_not_called()
