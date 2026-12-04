import json,unittest
from pathlib import Path
from build_dataset import build
from evaluator import run_case,evaluate
ROOT=Path(__file__).resolve().parents[1]
class BenchmarkTests(unittest.TestCase):
    def test_count(self): self.assertEqual(len(build()),12)
    def test_unique(self): self.assertEqual(len({t['id'] for t in build()}),12)
    def test_categories(self): self.assertEqual({t['category'] for t in build()},{'implementation','debugging','business_logic'})
    def test_case_count(self): self.assertEqual(sum(len(t['cases']) for t in build()),48)
    def test_reproducibility(self): self.assertEqual(build(),json.loads((ROOT/'data/benchmark.json').read_text(encoding='utf-8')))
    def test_prompts(self):
        for p in json.loads((ROOT/'data/prompts.json').read_text(encoding='utf-8')): self.assertNotIn('reference',p); self.assertNotIn('cases',p)
    def test_reference(self):
        for t in build():
            for i,c in enumerate(t['cases']):
                with self.subTest(task=t['id'],case=i): self.assertEqual(run_case(t['reference'],c['args'],c['expected']), 'pass')
    def test_pass(self): self.assertEqual(run_case('def solve(x): return x',[1],1),'pass')
    def test_wrong(self): self.assertEqual(run_case('def solve(x): return 2',[1],1),'wrong_answer')
    def test_type(self): self.assertEqual(run_case('def solve(x): return True',[1],1),'wrong_answer')
    def test_exception(self): self.assertEqual(run_case('def solve(x): raise ValueError()',[1],1),'runtime_error')
    def test_syntax(self): self.assertEqual(run_case('def solve(',[],None),'runtime_error')
    def test_timeout(self): self.assertEqual(run_case('def solve():\n    while True: pass',[],None,.2),'timeout')
    def test_output(self): self.assertEqual(run_case('def solve():\n    print("debug")\n    return 1',[],1),'invalid_output')
    def test_missing(self): self.assertEqual(evaluate(build()[:1],{})['overall']['outcomes'],{'missing_submission':4})
    def test_unknown(self):
        with self.assertRaises(ValueError): evaluate(build(),{'unknown':'x'})
    def test_invalid_submission(self):
        with self.assertRaises(ValueError): evaluate(build(),[])
    def test_demo(self):
        tasks=build(); subs={t['id']:t['starter'] for t in tasks if t['category']=='debugging'}; selected=[t for t in tasks if t['id'] in subs]; result=evaluate(selected,subs);self.assertEqual(result['overall']['tasks_passed'],0)
if __name__=='__main__': unittest.main()
