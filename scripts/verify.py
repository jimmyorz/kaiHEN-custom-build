"""Validate the original ZIP in place and report build provenance."""
import hashlib
import json
import os
from pathlib import Path
import re
from zipfile import ZipFile

SD = 'sdcard/'
K = SD + 'kaihen/'
LIB = K + 'lib/'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(path, packages, makefile):
    with ZipFile(path) as z:
        names = set(z.namelist())
        require(len(names) == len(z.infolist()), 'Duplicate paths')
        for item in z.infolist():
            name = item.filename
            require(not name.startswith('/') and '\\' not in name and ':' not in name
                    and not set(name.rstrip('/').split('/')) & {'', '.', '..'}
                    and (item.external_attr >> 28) != 10, f'Unsafe path: {name}')
        require(z.testzip() is None, 'Bad CRC')
        required = ['bootstrap.bin', SD + 'hbmenu.nro', SD + 'switch/ounceshell/ounceshell.nro',
                    K + 'bootstrap.bin', K + 'system.json', 'licenses/kaiHEN-GPL-2.0.txt',
                    'licenses/ounceshell-GPL-3.0.txt', 'licenses/libkaihen-ISC.txt']
        required += [K + 'bin/' + p for p in ['ro/main', 'hen/main', 'game/main',
                                               'attach/subsdk', 'attach/subsdk_cpu', 'attach/subsdk_fps']]
        for name in required:
            require(name in names and z.getinfo(name).file_size, f'Missing or empty: {name}')
        require(z.read('bootstrap.bin') == z.read(K + 'bootstrap.bin'), 'Bootstrap mismatch')
        require(z.read(K + 'bin/attach/subsdk') == z.read(K + 'bin/attach/subsdk_fps'),
                'Default attach module mismatch')
        manifest = json.loads(z.read(K + 'system.json'))
        seen = set()
        components = set()
        for c in manifest['components']:
            pkg = c['name']
            require(pkg not in components and c['version'] == packages[pkg]
                    and c['version'] != 'unknown' and c['files'], f'Invalid package: {pkg}')
            components.add(pkg)
            for f in c['files']:
                name = SD + f['path']
                require(name.startswith(LIB) and name not in seen, name)
                data = z.read(name)
                require(data and len(data) == f['size'] and
                        hashlib.sha256(data).hexdigest() == f['sha256'], name)
                seen.add(name)
        require({'libounce', 'ouncevk'} <= components, 'Missing runtime package')
        actual = {n for n in names if n.startswith(LIB) and not n.endswith('/')}
        expected = set()
        for pkg in ('LIBOUNCE', 'OUNCEVK'):
            rule = re.search(r'^' + pkg + r'_SHARED\s*:=\s*(.+)$',
                             makefile.replace('\\' + chr(10), ' '), re.M)
            require(rule, 'Review updated release rules: ' + pkg)
            expected.update(LIB + f for f in rule[1].split())
        require(seen == actual and expected <= actual, 'Library list mismatch')
        return manifest


if __name__ == '__main__':
    out = Path('out')
    packages = dict(line.split(maxsplit=1) for line in Path('packages').read_text().splitlines())
    manifest = verify(out / 'kaiHEN.zip', packages, Path('src/release/Makefile').read_text())
    sources = {}
    dockerfile = Path('src/Dockerfile').read_text()
    for key, directory in [('HBLOADER', 'nx-hbloader'), ('HBMENU', 'nx-hbmenu'),
                           ('OUNCESHELL', 'ounceshell')]:
        url = re.search(r'^ARG ' + key + r'_URL=(.+)$', dockerfile, re.M)[1]
        sha = re.search(r'^ARG ' + key + r'_COMMIT=([0-9a-f]{40})$', dockerfile, re.M)[1]
        require(Path(directory + '.sha').read_text().strip() == sha, directory + ' SHA mismatch')
        sources[directory] = dict(url=url, commit=sha)
    for key, repo in [('KAI', 'kaihen'), ('SDK', 'ounce-devkit')]:
        sources[repo] = dict(url='https://github.com/ouncebrew/' + repo, commit=os.environ[key])
    info = dict(sources=sources, packages=packages, manifest=manifest,
                tests=Path('tests.txt').read_text().splitlines(),
                compiler=Path('compiler').read_text().strip(), base=Path('base').read_text().strip(),
                sha256=Path('out/kaiHEN.zip.sha256').read_text().split()[0],
                workflow=os.environ['GITHUB_SHA'], run=os.environ['GITHUB_RUN_ID'],
                date=os.environ['DATE'], architecture='linux/amd64')
    (out / 'build-info.json').write_text(json.dumps(info, indent=2) + '\n')
