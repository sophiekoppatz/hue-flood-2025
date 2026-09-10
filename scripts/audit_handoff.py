"""Check only repository upload files and verify their exact bytes on another clone."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'data/catalogues/handoff_files_sha256.json'
SUMMARY = ROOT / 'outputs/handoff_audit.json'
TEXT_TYPES = {'.md', '.py', '.js', '.json', '.csv', '.xml', '.log', '.txt', '.sld', '.prj', '.cpg', '.yml', '.yaml', '.toml'}


def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            value.update(block)
    return value.hexdigest()


def files():
    result = subprocess.run(['git', '-C', str(ROOT), 'ls-files', '--cached', '--others',
                             '--exclude-standard', '-z'], check=True, capture_output=True)
    names = sorted(set(n.decode('utf-8') for n in result.stdout.split(b'\0') if n))
    excluded = {MANIFEST.relative_to(ROOT).as_posix(), SUMMARY.relative_to(ROOT).as_posix()}
    for name in names:
        if name in excluded:
            continue
        path = (ROOT/name).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError('Unsafe or missing repository file: '+name)
        yield name, path


def audit():
    # This is deliberately confined to the upload inventory, never home/system files.
    # Matches are reported by filename and category only, never matching values.
    patterns = {
        'github_access_value': re.compile(r'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{50,})'),
        'private_key_block': re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
        'signed_azure_query': re.compile(r'[?&]sig=[A-Za-z0-9%+/]{15,}', re.I),
    }
    rows, findings = [], []
    checked_text = 0
    for name, path in files():
        if path.suffix.lower() in TEXT_TYPES or path.name in {'.gitattributes', '.gitignore'}:
            try:
                body = path.read_text(encoding='utf-8-sig')
            except UnicodeDecodeError:
                body = None
            if body is not None:
                checked_text += 1
                for category, pattern in patterns.items():
                    if pattern.search(body):
                        findings.append({'file': name, 'category': category})
        rows.append({'path': name, 'bytes': path.stat().st_size, 'sha256': digest(path)})
    summary = {'files': len(rows), 'bytes': sum(r['bytes'] for r in rows),
               'text_files_checked': checked_text, 'findings': findings,
               'scope': 'Repository upload files only; filenames/categories only for findings. This is a targeted check, not proof of absence of all sensitive information.'}
    SUMMARY.write_text(json.dumps(summary, indent=2), encoding='utf-8')
    if findings:
        print(json.dumps(summary, indent=2))
        raise SystemExit('Upload review required; no manifest written.')
    MANIFEST.write_text(json.dumps({'algorithm': 'SHA-256', 'files': rows}, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))


def verify():
    value = json.loads(MANIFEST.read_text(encoding='utf-8'))
    failures = []
    for row in value['files']:
        path = (ROOT/row['path']).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            failures.append({'file': row['path'], 'reason': 'missing/unsafe'})
        elif path.stat().st_size != row['bytes'] or digest(path) != row['sha256']:
            failures.append({'file': row['path'], 'reason': 'size or SHA-256 mismatch'})
    print(json.dumps({'checked':len(value['files']), 'failures':failures}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    verify() if args.verify else audit()
