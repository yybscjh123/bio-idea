"""Offline smoke tests for a clean installation. Run on Python 3.11+."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / 'modules'
TOOLS = ROOT / 'scripts/bio.py'


class Bundle(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='bio idea ')
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)

    def cli(self, *args, code=0):
        p = subprocess.run([sys.executable, str(TOOLS), *args], cwd=self.cwd,
                           capture_output=True, encoding='utf-8',timeout=60,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        self.assertEqual(p.returncode, code, p.stdout[-1000:]+p.stderr[-1000:])
        return p.stdout

    def test_bundle(self):
        self.assertEqual(self.cli('check').count(' OK'),8)
        self.assertEqual(list(ROOT.rglob('SKILL.md')),[ROOT/'SKILL.md'])
        index = json.loads((MODULES/'manifest.json').read_text(encoding='utf8'))
        self.assertEqual(len(index),8)
        route = (ROOT/'SKILL.md').read_text(encoding='utf8')
        for module in index:
            if module!='paper-search':
                self.assertIn('modules/'+module+'/GUIDE.md',route)
        for f in ROOT.rglob('*.md'):
            if '.git' in f.parts:
                continue
            for link in re.findall(r'\]\(([^()\s]+)\)', f.read_text(encoding='utf8')):
                if ':' not in link and not link.startswith('#') and link!='...':
                    self.assertTrue((f.parent/link.split('#')[0]).exists(), (f,link))
        for f in MODULES.rglob('*.py'):
            compile(f.read_bytes(),str(f),'exec')

    def test_hypotheses(self):
        mod='hypothesis-generation'
        files=MODULES/mod/'assets'
        for cmd,inputs in [
            ('validate_hypothesis_schema',['hypothesis_record_template.json']),
            ('validate_prediction_matrix',['prediction_rival_matrix_template.csv']),
            ('check_falsification_controls',['falsification_controls_template.json']),
            ('check_operationalization',['operationalization_template.json']),
            ('audit_evidence_ledger',['evidence_ledger_template.csv','search_boundary_template.json'])]:
            with self.subTest(cmd=cmd):
                report=json.loads(self.cli('run',mod,cmd,*[str(files/i) for i in inputs]))
                self.assertFalse(report.get('errors'))
        self.cli('run',mod,'generate_preregistration_scaffold',str(files/'hypothesis_record_template.json'),'-o','plan.md')
        self.assertGreater((self.cwd/'plan.md').stat().st_size,500)
        self.cli('run',mod,'lint_causal_claims','--help')

    def test_brainstorm(self):
        mod='scientific-brainstorming'
        self.cli('run',mod,'session_scaffold','--session-id','study01','--title','Two study designs',
                 '--question','Which public cohort has independent validation data?',
                 '--participant','P01','--output','session.json')
        self.cli('run',mod,'validate_register','session.json','--output','review.json')
        ref=(MODULES/mod/'references/idea_evaluation.md').read_text(encoding='utf8')
        for filename,tag in [('scores.csv','csv'),('criteria.json','json')]:
            (self.cwd/filename).write_text(ref.split('```'+tag+'\n')[1].split('```')[0],encoding='utf8')
        self.cli('run',mod,'evaluate_matrix','scores.csv','--config','criteria.json','--output','matrix.json')
        self.assertIn('I002',(self.cwd/'matrix.json').read_text(encoding='utf8'))

    def test_ideas(self):
        run=str(self.cwd/'new-run')
        cli=['run','idea-spark','run']
        request=['--dir',run,'--query','Robust evaluation under dataset shift']
        self.assertIn('quality_init',self.cli(*cli,'next',*request))
        self.cli(*cli,'quality_init',*request)
        self.assertTrue((Path(run)/'run_contract.json').is_file())
        self.assertIn('Phase 0',self.cli(*cli,'next','--dir',run))
        self.cli('run','idea-spark','../run',code=1)

    def test_old_search(self):
        sys.path.insert(0,str(ROOT/'scripts'))
        from search import SOURCES,merge
        self.assertEqual(len(SOURCES),8)
        row=dict(source='pubmed',kind='publication',title='Example',url='https://example.org',abstract='',doi='10.1234/a')
        rows=merge([row,dict(row,source='crossref'),dict(row,kind='preprint')])
        self.assertEqual(len(rows),2)
        self.assertEqual(rows[0]['sources'],['pubmed','crossref'])


if __name__ == '__main__':
    unittest.main()
