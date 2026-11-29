import unittest,json,sys,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from assist_layout import solve
class Tests(unittest.TestCase):
 def scene(self):
  return {'bounds':[0,0,300,240],'labels':[{'id':'A','anchor':[70,110],'layouts':[{'width':76,'height':40}],'pointer':'triangle','tip_width':8},{'id':'B','anchor':[205,110],'layouts':[{'width':76,'height':40}]}],'routes':[{'points':[[20,110],[280,110]],'width':5}],'search':{'distances':[18,30,50,70],'tangents':[10,20,30],'candidates_per_label':60}}
 def test_triangle_and_line(self):
  s=self.scene();r=solve(s);self.assertEqual(r['status'],'complete');self.assertEqual(r['final']['conflict_pairs'],0);self.assertTrue(all(c['angle']>90 for c in r['layout']));self.assertEqual([c['anchor'] for c in r['layout']],[tuple(l['anchor']) for l in s['labels']])
 def test_lock(self):
  s=self.scene();r=solve(s);a=r['layout'][0];s['labels'][0]['locked']={k:a[k] for k in ('rect','edge','fraction','layout')};q=solve(s);self.assertEqual(q['layout'][0],a)
 def test_no_solution(self):
  s=self.scene();s['bounds']=[0,0,20,20];r=solve(s);self.assertEqual(r['status'],'needs_agent_review');self.assertEqual(r['final']['unplaced'],['A','B'])
 def test_determinism(self):
  s=self.scene();self.assertEqual(solve(s),solve(s))
 def test_input_unchanged(self):
  s=self.scene();old=copy.deepcopy(s);solve(s);self.assertEqual(s,old)
 def test_real_chain(self):
  s=json.loads((ROOT/'examples/chain-layout/scene.json').read_text());r=solve(s);self.assertEqual(r['initial']['placed'],29);self.assertEqual(r['final']['placed'],31);self.assertEqual(r['final']['conflict_pairs'],0);self.assertTrue(any(e['kind']=='recover' and len(e['changed'])>=3 for e in r['events']));self.assertEqual(r['schema'],'spo-layout-assist/0.2')
  self.assertEqual(r['final'],{'placed': 31, 'unplaced': [], 'conflict_pairs': 0, 'total_leader_length': 533.34, 'mean_leader_length': 17.2, 'max_leader_length': 17.2, 'min_angle': 125.54, 'max_angle': 125.54, 'cost': 583.344})
 def test_approved_dense_quarter(self):
  import xml.etree.ElementTree as ET
  folder=ROOT/'examples/dense-quarter';s=json.loads((folder/'scene.json').read_text());r=solve(s);expected=json.loads((folder/'expected.json').read_text())
  self.assertEqual(r['initial']['placed'],9);self.assertEqual(r['final']['placed'],12);self.assertEqual(r['final']['unplaced'],[]);self.assertEqual(r['final']['conflict_pairs'],0);self.assertEqual(r['joint_search']['status'],'recovered');self.assertTrue(any(e['kind']=='joint_cluster_recover' for e in r['events']));self.assertEqual(r['final'],expected['final']);self.assertEqual(json.loads(json.dumps(r['layout'])),expected['layout'])
  anchors={l['id']:l['anchor'] for l in s['labels']};root=ET.parse(folder/'approved.svg').getroot();paths={el.get('id'):el.get('d') for el in root.iter() if (el.get('id') or '').startswith('leader-')};self.assertEqual(len(paths),12)
  for c in r['layout']:
   self.assertEqual(list(c['anchor']),anchors[c['label']]);self.assertGreater(c['angle'],90);self.assertEqual(paths['leader-'+c['label']],f"M{anchors[c['label']][0]} {anchors[c['label']][1]}L{c['port'][0]} {c['port'][1]}")
 def test_invalid_joint_cluster(self):
  s=self.scene();s['search']['joint_cluster']=['missing'];self.assertRaisesRegex(ValueError,'joint_cluster',solve,s)
 def test_joint_budget(self):
  s=self.scene();s['bounds']=[0,0,20,20];s['search'].update(joint_cluster=['A','B'],joint_work=1);r=solve(s);self.assertEqual(r['status'],'needs_agent_review');self.assertLessEqual(r['joint_search']['work'],1);self.assertEqual(r['joint_search']['status'],'no_candidate_solution')
if __name__=='__main__':unittest.main(verbosity=2)
