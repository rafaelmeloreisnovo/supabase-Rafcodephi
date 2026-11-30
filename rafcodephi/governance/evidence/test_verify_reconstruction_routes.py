# SPDX-License-Identifier: Apache-2.0
"""Synthetic Git fixture; exercises the real route verifier without a database."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

VERIFIER = Path(__file__).with_name('verify_reconstruction_routes.py')

class RouteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.git('init', '-q')
        self.git('config', 'user.name', 'Synthetic fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        for p, content in {'LICENSE':'fixture license\n', 'rafcodephi/README.md':'readme\n', 'rafcodephi/AGENTS.md':'agents\n', 'rafcodephi/a.sql':'SELECT 1;\n', 'rafcodephi/b.sql':'SELECT 2;\n'}.items():
            self.put(p, content)
        self.git('add', '.')
        self.git('commit', '-qm', 'synthetic predecessor')
        head = self.git('rev-parse', 'HEAD')
        self.folder = self.root / 'rafcodephi/governance/evidence'
        self.folder.mkdir(parents=True)
        self.script = self.folder / VERIFIER.name
        shutil.copyfile(VERIFIER, self.script)
        self.catalog = self.folder / 'reconstruction_routes.v1.json'
        inventory = []
        for row in self.git('ls-tree', '-r', head, '--', 'rafcodephi').splitlines():
            meta, path = row.split('\t', 1)
            inventory.append({'path':path,'git_blob_sha1':meta.split()[2]})
        self.doc = {'predecessor_commit':head,'predecessor_overlay_tree':self.git('rev-parse',head+':rafcodephi'),'root_license_blob_sha1':self.git('rev-parse',head+':LICENSE'),'claim_allowed':False,'inventory':inventory,'mutable_pointers':['rafcodephi/README.md','rafcodephi/AGENTS.md'],'routes':[{'id':'R01','sql':['rafcodephi/a.sql'],'docs':['rafcodephi/README.md'],'depends_on':[],'claim_allowed':False},{'id':'R02','sql':['rafcodephi/b.sql'],'docs':[],'depends_on':['R01'],'claim_allowed':False}],'dependency_order':['R01','R02'],'entrypoints':['rafcodephi/README.md']}
        self.put('rafcodephi/README.md','readme\nnew pointer\n')

    def git(self,*args):
        return subprocess.check_output(['git','-C',str(self.root),*args],text=True).strip()

    def put(self,path,content):
        p=self.root/path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(content,encoding='utf-8')

    def check(self,ok,doc=None):
        self.catalog.write_text(json.dumps(self.doc if doc is None else doc),encoding='utf-8')
        r=subprocess.run([sys.executable,str(self.script)],capture_output=True,text=True)
        self.assertEqual(r.returncode==0,ok,r.stdout+r.stderr)

    def test_valid(self): self.check(True)
    def test_sql_mutation(self): self.put('rafcodephi/a.sql','SELECT 3;\n'); self.check(False)
    def test_missing_file(self): (self.root/'rafcodephi/a.sql').unlink(); self.check(False)
    def test_nonadditive_pointer(self): self.put('rafcodephi/README.md','changed\n'); self.check(False)
    def test_license_mutation(self): self.put('LICENSE','changed\n'); self.check(False)
    def test_missing_inventory(self): d=copy.deepcopy(self.doc); d['inventory'].pop(); self.check(False,d)
    def test_duplicate_sql(self): d=copy.deepcopy(self.doc); d['routes'][1]['sql'].append('rafcodephi/a.sql'); self.check(False,d)
    def test_cycle(self): d=copy.deepcopy(self.doc); d['routes'][0]['depends_on']=['R02']; self.check(False,d)
    def test_unknown_dependency(self): d=copy.deepcopy(self.doc); d['routes'][1]['depends_on']=['R99']; self.check(False,d)
    def test_promoted_claim(self): d=copy.deepcopy(self.doc); d['routes'][0]['claim_allowed']=True; self.check(False,d)
    def test_symlink(self): p=self.root/'rafcodephi/a.sql'; p.unlink(); p.symlink_to('b.sql'); self.check(False)
    def test_missing_entrypoint(self): d=copy.deepcopy(self.doc); d['entrypoints'].append('rafcodephi/missing'); self.check(False,d)

if __name__ == '__main__': unittest.main(verbosity=2)
