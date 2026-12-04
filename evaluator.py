"""Evaluate TRUSTED local Python submissions. This is not a security sandbox."""
import argparse,json,subprocess,sys,tempfile
from pathlib import Path
from collections import defaultdict,Counter
ROOT=Path(__file__).parent

def run_case(source,args,expected,timeout=2):
    # Separate process per test avoids accidental shared state; NOT a sandbox.
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'candidate.py'; path.write_text(source,encoding='utf-8')
        wrapper=Path(d)/'runner.py'
        wrapper.write_text("import json,sys,runpy\nfrom pathlib import Path\nsolve=runpy.run_path(str(Path(__file__).parent / 'candidate.py'))['solve']\nprint(json.dumps(solve(*json.loads(sys.stdin.read())),allow_nan=False))\n",encoding='utf-8')
        try:
            result=subprocess.run([sys.executable,'-I','-S',str(wrapper)],input=json.dumps(args),capture_output=True,text=True,timeout=timeout,cwd=d)
        except subprocess.TimeoutExpired: return 'timeout'
        if result.returncode: return 'runtime_error'
        try: actual=json.loads(result.stdout)
        except (ValueError,TypeError): return 'invalid_output'
        return 'pass' if json.dumps(actual,sort_keys=True)==json.dumps(expected,sort_keys=True) else 'wrong_answer'

def evaluate(tasks,submissions,timeout=2):
    if not isinstance(submissions,dict): raise ValueError('Submission must be an object keyed by task ID')
    ids={t['id'] for t in tasks}
    if len(ids)!=len(tasks) or set(submissions)-ids: raise ValueError('Duplicate task IDs or unknown submission ID')
    rows=[]
    for t in tasks:
        source=submissions.get(t['id'])
        outcomes=[run_case(source,c['args'],c['expected'],timeout) if isinstance(source,str) else 'missing_submission' for c in t['cases']]
        rows.append(dict(id=t['id'],category=t['category'],passed=all(x=='pass' for x in outcomes),outcomes=outcomes))
    def summary(rs):
        outcomes=Counter(x for r in rs for x in r['outcomes']); n=len(rs); tests=sum(outcomes.values())
        return dict(tasks=n,tasks_passed=sum(r['passed'] for r in rs),task_accuracy=sum(r['passed'] for r in rs)/n if n else 0,test_cases=tests,test_cases_passed=outcomes['pass'],case_accuracy=outcomes['pass']/tests if tests else 0,outcomes=dict(outcomes))
    groups=defaultdict(list)
    for r in rows: groups[r['category']].append(r)
    return dict(overall=summary(rows),by_category={k:summary(v) for k,v in sorted(groups.items())},tasks=rows)

def main():
    p=argparse.ArgumentParser(description=__doc__); g=p.add_mutually_exclusive_group(required=True);g.add_argument('--demo',action='store_true');g.add_argument('--reference',action='store_true');g.add_argument('--submissions',type=Path);p.add_argument('--output',type=Path,default=ROOT/'report.json');p.add_argument('--trusted-code',action='store_true',help='Required for external submissions; inspect them first.'); a=p.parse_args()
    if a.submissions and not a.trusted_code: p.error('Only run reviewed, trusted code; use --trusted-code to acknowledge.')
    path=ROOT/'data'/('demo_submissions.json' if a.demo else 'reference_submissions.json') if not a.submissions else a.submissions
    report=evaluate(json.loads((ROOT/'data/benchmark.json').read_text(encoding='utf-8')),json.loads(path.read_text(encoding='utf-8')));report['source']='synthetic deliberately buggy demo' if a.demo else 'reference solutions' if a.reference else 'supplied trusted code; provenance unverified';a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report['overall'],indent=2))
if __name__=='__main__': main()
