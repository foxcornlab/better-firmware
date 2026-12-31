import unittest,tempfile
from pathlib import Path
from state import State
class StateTests(unittest.TestCase):
 def test_stage_revert_apply_and_restart(self):
  with tempfile.TemporaryDirectory() as d:
   defaults={'wireless':{'ap':{'.type':'wifi-iface','.name':'ap','ssid':'Example'}}}
   path=Path(d)/'state.json';s=State(defaults,path)
   self.assertEqual(s.rpc('changes',{}),{'changes':{}})
   s.rpc('get',{'config':'wireless'});self.assertFalse(s.changes)
   s.rpc('set',{'config':'wireless','section':'ap','values':{'ssid':'Lab'}})
   self.assertEqual(s.applied['wireless']['ap']['ssid'],'Example')
   self.assertTrue(s.changes);s.revert();self.assertEqual(s.values,defaults)
   s.rpc('set',{'config':'wireless','section':'ap','values':{'ssid':'Lab'}});s.apply()
   self.assertEqual(State(defaults,path).values['wireless']['ap']['ssid'],'Lab')
   s.reset();self.assertEqual(s.applied,defaults)
 def test_add_delete_and_read_only_metadata(self):
  with tempfile.TemporaryDirectory() as d:
   s=State({'network':{}},Path(d)/'state.json')
   sec=s.rpc('add',{'config':'network','type':'interface','values':{'proto':'none'}})['section']
   with self.assertRaises(ValueError):s.rpc('set',{'config':'network','section':sec,'values':{'.type':'bad'}})
   s.rpc('delete',{'config':'network','section':sec});self.assertFalse(s.values['network'])
if __name__=='__main__':unittest.main()
