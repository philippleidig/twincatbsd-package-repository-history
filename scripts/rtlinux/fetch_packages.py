"""Fetches the package catalogue of the Beckhoff RT Linux apt repository.

The repository (https://deb.beckhoff.com/debian) needs a myBeckhoff login. It is
read from the environment variables BECKHOFF_DEB_LOGIN and BECKHOFF_DEB_PASSWORD
and only ever handed to requests; it is never printed.

For every architecture of the tracked suite the script stores, in
data/rtlinux/<distribution>/<arch>/:
  - packagesite.json    the current catalogue, mapped onto the package schema of
                        the package browser (the same one TwinCAT/BSD uses)
  - packagehistory.json the version of every package per snapshot; a snapshot is
                        identified by the Date of the suite's InRelease file

In addition data/rtlinux/published.json records, for every package version found
in the repository pool, the date its .deb file appeared on the server. Versions
stay in that file after Beckhoff removes them from the pool.
"""

import json
import os
import re
import sys
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import requests

REPOSITORY_URL = 'https://deb.beckhoff.com/debian/'
DISTRIBUTION = 'trixie'
SUITE = 'trixie-stable'
COMPONENT = 'main'
ARCHITECTURES = ['amd64', 'arm64']

DATA_PATH = os.path.join('data', 'rtlinux')
PUBLISHED_PATH = os.path.join(DATA_PATH, 'published.json')
PACKAGESITE_JSON = 'packagesite.json'
PACKAGEHISTORY_JSON = 'packagehistory.json'
README_PATH = 'README.md'
README_HEADING = f'### {SUITE}'

TIMEOUT = 120


# --------------------------------------------------------------------------- HTTP

def create_session():
    session = requests.Session()
    login = os.environ.get('BECKHOFF_DEB_LOGIN')
    password = os.environ.get('BECKHOFF_DEB_PASSWORD')
    if login and password:
        session.auth = (login, password)
    else:
        print('BECKHOFF_DEB_LOGIN / BECKHOFF_DEB_PASSWORD not set, requesting without credentials.')
    return session


def get_text(session, url):
    response = session.get(url, timeout=TIMEOUT)
    if response.status_code != 200:
        # Never print the response headers or the request: they may carry the credentials.
        sys.exit(f'ERROR: {url} answered with HTTP {response.status_code}.')
    return response.text


# ------------------------------------------------------------------ Debian parsing

def parse_control_stanzas(text):
    """Parses a Debian control file (Packages, Release) into a list of dicts."""
    stanzas = []
    for block in re.split(r'\n\s*\n', text.strip()):
        fields = {}
        key = None
        for line in block.split('\n'):
            if line[:1] in (' ', '\t') and key:
                fields[key] += '\n' + line[1:]
            elif ':' in line:
                key, value = line.split(':', 1)
                fields[key] = value.strip()
        if fields:
            stanzas.append(fields)
    return stanzas


def strip_pgp_signature(text):
    """Returns the signed content of an InRelease file."""
    if text.startswith('-----BEGIN PGP SIGNED MESSAGE-----'):
        body = text.split('\n\n', 1)[1]
        return body.split('-----BEGIN PGP SIGNATURE-----', 1)[0]
    return text


def parse_dependencies(*values):
    """Maps Depends/Pre-Depends onto {name: {origin, version}}.

    Of alternatives ("a | b") the first one is kept, architecture qualifiers
    (":any") are dropped and the version constraint is kept as text, e.g. ">= 2.38".
    """
    deps = {}
    for value in values:
        if not value:
            continue
        for group in value.split(','):
            first = group.split('|')[0].strip()
            match = re.match(r'^([^\s(:]+)(?::\S+)?\s*(?:\(([^)]*)\))?', first)
            if not match:
                continue
            name, constraint = match.group(1), (match.group(2) or '').strip()
            deps.setdefault(name, {'origin': name, 'version': constraint})
    return deps


def split_description(description):
    lines = description.split('\n')
    summary = lines[0].strip()
    body = '\n'.join('' if line.strip() == '.' else line.strip() for line in lines[1:]).strip()
    return summary, body


def to_package(stanza):
    """Maps a Debian package stanza onto the package schema of the package browser."""
    summary, body = split_description(stanza.get('Description', ''))
    source = stanza.get('Source', stanza['Package']).split(' ')[0]
    package = {
        'name': stanza['Package'],
        'origin': f"{stanza.get('Section', 'misc')}/{source}",
        'version': stanza['Version'],
        'comment': summary,
        'maintainer': stanza.get('Maintainer', ''),
        'www': stanza.get('Homepage', ''),
        'abi': f"Debian:{DISTRIBUTION}:{stanza.get('Architecture', '')}",
        'arch': stanza.get('Architecture', ''),
        'prefix': '/',
        'sum': stanza.get('SHA256', ''),
        'flatsize': int(stanza.get('Installed-Size', '0') or 0) * 1024,
        'path': stanza.get('Filename', ''),
        'repopath': stanza.get('Filename', ''),
        'licenselogic': 'single',
        'licenses': [],
        'pkgsize': int(stanza.get('Size', '0') or 0),
        'desc': body,
        'categories': [stanza.get('Section', 'misc')],
    }
    deps = parse_dependencies(stanza.get('Pre-Depends'), stanza.get('Depends'))
    if deps:
        package['deps'] = deps
    for field, key in (('Recommends', 'recommends'), ('Suggests', 'suggests')):
        if stanza.get(field):
            package[key] = stanza[field]
    return package


# ------------------------------------------------------------------------ storage

def load_json(path, default):
    if os.path.exists(path):
        with open(path, 'r') as file:
            return json.load(file)
    return default


def save_json(data, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as file:
        json.dump(data, file, indent=4)
        file.write('\n')
    print(f'Saved {path}.')


def snapshot_id(history, release_date, release_timestamp):
    """Returns the id of the snapshot (YYYY-MM-DD, with a suffix for a second one on
    the same day) and whether it is already recorded."""
    snapshot = release_date
    counter = 1
    while snapshot in history['builds']:
        if history['builds'][snapshot].get('release_timestamp') == release_timestamp:
            return snapshot, True
        counter += 1
        snapshot = f'{release_date}.{counter}'
    return snapshot, False


def record_snapshot(history, snapshot, build_info, packages):
    history['builds'] = {snapshot: build_info, **history['builds']}
    for name, package in packages.items():
        versions = history['packages'].setdefault(name, {'versions': {}})['versions']
        versions[snapshot] = package['version']
        versions = dict(sorted(versions.items(), key=lambda item: item[0], reverse=True))
        history['packages'][name]['versions'] = versions
    history['packages'] = dict(sorted(history['packages'].items(), key=lambda item: item[0].lower()))
    return history


# ------------------------------------------------------------------- pool dates

def parse_listing(html):
    """Reads the rows (name, size, last modified) of a directory listing."""
    rows = []
    for row in re.findall(r'<tr>(.*?)</tr>', html, re.S):
        cells = [' '.join(re.sub(r'<[^>]+>', ' ', cell).split())
                 for cell in re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)]
        if len(cells) == 3 and cells[0] != '../':
            rows.append(cells)
    return rows


def update_published_dates(session):
    """Adds every package version found in the pool with the date of its .deb file."""
    published = load_json(PUBLISHED_PATH, {})
    pool_url = f'{REPOSITORY_URL}pool/{COMPONENT}/'
    added = 0

    for prefix, _, _ in parse_listing(get_text(session, pool_url)):
        for source, _, _ in parse_listing(get_text(session, pool_url + prefix)):
            for filename, _, modified in parse_listing(get_text(session, pool_url + prefix + source)):
                match = re.match(r'^(.+?)_(.+?)_([^_]+)\.deb$', filename)
                if not match or match.group(1).endswith('-dbgsym'):
                    continue
                name, version = match.group(1), match.group(2)
                versions = published.setdefault(name, {})
                if version not in versions:
                    added += 1
                if version not in versions or modified < versions[version]:
                    versions[version] = modified

    published = {
        name: dict(sorted(versions.items(), key=lambda item: item[1], reverse=True))
        for name, versions in sorted(published.items(), key=lambda item: item[0].lower())
    }
    save_json(published, PUBLISHED_PATH)
    print(f'Pool: {added} new package versions.')
    return added


# ------------------------------------------------------------------------- README

def update_readme(release_date, counts, update_date):
    with open(README_PATH, 'r') as file:
        content = file.read()

    columns = ' | '.join(f'{arch} Packages' for arch in ARCHITECTURES)
    separator = '|'.join('-' * (len(arch) + 11) for arch in ARCHITECTURES)
    values = ' | '.join(str(counts.get(arch, '-')) for arch in ARCHITECTURES)
    new_row = f'| {release_date} | {SUITE} | {values} | {update_date} |\n'

    pattern = re.compile(
        rf'(^{re.escape(README_HEADING)}\s*\n+\| Release Date .*\|\n\|[-|]+\|\n(?:\|.*\|\n)*)',
        re.MULTILINE,
    )
    match = pattern.search(content)
    if match:
        content = content[:match.end()] + new_row + content[match.end():]
    else:
        if not content.endswith('\n'):
            content += '\n'
        content += (f'\n{README_HEADING}\n\n'
                    f'| Release Date | Suite | {columns} | Update Date |\n'
                    f'|--------------|-------|{separator}|-------------|\n' + new_row)

    with open(README_PATH, 'w') as file:
        file.write(content)
    print(f'README table {README_HEADING} updated.')


# ---------------------------------------------------------------------------- run

def set_environment_variable(name, value):
    if 'GITHUB_ENV' in os.environ:
        with open(os.environ['GITHUB_ENV'], 'a') as github_env:
            github_env.write(f'{name}={value}\n')
    print(f'{name}={value}')


def run():
    session = create_session()
    suite_url = f'{REPOSITORY_URL}dists/{SUITE}/'

    release = parse_control_stanzas(strip_pgp_signature(get_text(session, suite_url + 'InRelease')))[0]
    release_time = parsedate_to_datetime(release['Date']).astimezone(timezone.utc)
    release_date = release_time.strftime('%Y-%m-%d')
    release_timestamp = release_time.strftime('%Y-%m-%dT%H:%M:%SZ')
    print(f'{SUITE}: {release_timestamp}')

    today = datetime.today().strftime('%Y-%m-%d')
    recorded = []
    counts = {}

    for arch in ARCHITECTURES:
        arch_path = os.path.join(DATA_PATH, DISTRIBUTION, arch)
        history_path = os.path.join(arch_path, PACKAGEHISTORY_JSON)
        history = load_json(history_path, {'builds': {}, 'packages': {}})

        snapshot, known = snapshot_id(history, release_date, release_timestamp)
        if known:
            print(f'{arch}: snapshot {snapshot} is already recorded.')
            continue

        stanzas = parse_control_stanzas(
            get_text(session, f'{suite_url}{COMPONENT}/binary-{arch}/Packages'))
        packages = {s['Package']: to_package(s) for s in stanzas}
        packages = dict(sorted(packages.items(), key=lambda item: item[0].lower()))
        if not packages:
            sys.exit(f'ERROR: the {arch} catalogue of {SUITE} is empty.')
        counts[arch] = len(packages)

        build_info = {
            'release_date': release_date,
            'release_timestamp': release_timestamp,
            'os_version': f'Debian {DISTRIBUTION} ({SUITE})',
            'packages_count': len(packages),
            'update_date': today,
        }
        save_json(packages, os.path.join(arch_path, PACKAGESITE_JSON))
        save_json(record_snapshot(history, snapshot, build_info, packages), history_path)
        recorded.append(arch)
        print(f'{arch}: recorded snapshot {snapshot} with {len(packages)} packages.')

    new_versions = update_published_dates(session)

    if recorded:
        update_readme(release_date, counts, today)

    if recorded or new_versions:
        message = f'RT Linux {SUITE} {release_date}'
        if recorded:
            message += f" ({', '.join(recorded)})"
        if new_versions:
            message += f', {new_versions} new package versions in the pool'
        set_environment_variable('REPOSITORY_UPDATED', 'true')
        set_environment_variable('COMMIT_MESSAGE', message)
    else:
        set_environment_variable('REPOSITORY_UPDATED', 'false')

    print('Process completed successfully!')


if __name__ == '__main__':
    run()
