#!/usr/bin/env python3
"""Single front door to the bundled research modules. No network in check or list."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MODULES = ROOT / 'modules'
INDEX = json.loads((MODULES/'manifest.json').read_text(encoding='utf-8'))
REQUIREMENTS = ROOT/'requirements.txt'
# Reuse the same isolated environment across updates with unchanged dependencies.
CACHE = Path(os.getenv('LOCALAPPDATA') or os.getenv('XDG_CACHE_HOME') or
             (Path.home() / ('Library/Caches' if sys.platform == 'darwin' else '.cache')))
ENV = CACHE / 'bio-idea' / ('runtime-' + hashlib.sha256(REQUIREMENTS.read_bytes()).hexdigest()[:12])
PY = ENV/('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
DEPS = "import requests,bs4,feedparser,openreview,pymupdf"
READY = ENV/'.bio-idea-ready'


def verify():
    failures = []
    for key, data in INDEX.items():
        files = data['files']
        bad = []
        for rel, expected in files.items():
            p = MODULES/key/rel
            if (not p.is_file() or p.is_symlink() or
                hashlib.sha256(p.read_bytes().replace(b'\r\n', b'\n')).hexdigest() != expected):
                bad.append(rel)
        print(key, len(files), 'OK' if not bad else 'missing/changed: '+', '.join(bad))
        failures.extend(bad)
    if list(MODULES.rglob('SKILL.md')) or not (ROOT/'SKILL.md').is_file():
        failures.append('invalid skill layout')
    return int(bool(failures))


def runtime():
    if PY.is_file() and READY.is_file():
        return str(PY)
    return sys.executable


def provision():
    if sys.version_info < (3,11):
        raise SystemExit('Run setup with Python 3.11 or newer.')
    if verify():
        raise SystemExit('Repair the installation before setup.')
    if not PY.is_file():
        subprocess.run([sys.executable,'-m','venv',str(ENV)],check=True)
    subprocess.run([str(PY),'-m','pip','install','--disable-pip-version-check','-r',str(REQUIREMENTS)],check=True)
    subprocess.run([str(PY),'-c',DEPS],check=True)
    READY.touch()
    print('Ready:',PY)


def run(name, tool, args):
    if not tool.isidentifier() or tool.startswith('_'):
        raise SystemExit('Expected a script name without extension')
    rel = 'scripts/'+tool+('.sh' if name=='scoop-check' else '.py')
    if rel not in INDEX[name]['files']:
        raise SystemExit('No such bundled script. See the module GUIDE.md.')
    source = MODULES/name
    entry = source/rel
    env = os.environ.copy()
    py = runtime()
    env.update(BIO_IDEA_ROOT=str(ROOT), SKILL_DIR=str(source),
               PYTHONDONTWRITEBYTECODE='1', PYTHONUTF8='1',
               PATH=str(Path(py).parent)+os.pathsep+env.get('PATH',''))
    if not env.get('SEMANTICSCHOLAR_API_KEY'):
        key = env.get('S2_API_KEY') or env.get('SEMANTIC_SCHOLAR_API_KEY')
        if key:
            env['SEMANTICSCHOLAR_API_KEY'] = key
    if name == 'scoop-check':
        if not shutil.which('bash'):
            raise SystemExit('Use Bash or WSL for the PDF helper.')
        env['CLAUDE_PROJECT_DIR'] = str(Path.cwd())
        cmd = ['bash',str(entry)]
    else:
        if py == sys.executable and sys.version_info < (3,11):
            raise SystemExit('Use Python 3.11+ for module tools or run setup with it first.')
        cmd = [py,str(entry)]
    return subprocess.call(cmd+args,env=env)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action',required=True)
    sub.add_parser('list',help='Locate the internal guides')
    sub.add_parser('check',help='Check module files locally')
    sub.add_parser('setup',help='Install advanced Python dependencies into a separate environment')
    sub.add_parser('python',help='Print the selected Python executable')
    go = sub.add_parser('run',help='Run a module script in the calling project')
    go.add_argument('module',choices=INDEX)
    go.add_argument('script')
    go.add_argument('args',nargs=argparse.REMAINDER)
    a = parser.parse_args()
    if a.action == 'list':
        for key in INDEX:
            print(key, MODULES/key/'GUIDE.md')
    elif a.action == 'check':
        return verify()
    elif a.action == 'setup':
        provision()
    elif a.action == 'python':
        print(runtime())
    else:
        return run(a.module,a.script,a.args)
    return 0


if __name__ == '__main__':
    sys.exit(main())
