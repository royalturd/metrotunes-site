"""Builds the website: fills index.html with the latest releases and change logs of both apps.

    python site/build.py OUT [--data FOLDER]

Everything between <!--name--> and <!--/name--> in index.html is replaced when there is news for it, and
left as written when there is not (Windows Phone 8.1 until its repository is public and has a release).
--data reads the replies from files instead of GitHub, for tests: <repo>.releases.json and <repo>.md.
"""
import datetime, html, json, os, re, shutil, sys, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OWNER = 'royalturd'
W10, WP81 = 'Metrotunes', 'Metrotunes_8.1'
MONTHS = 'January February March April May June July August September October November December'.split()


def fetch(url, accept):
    """The reply, or None when there is no such thing (or it is private). Any other trouble stops the build."""
    head = {'Accept': accept, 'User-Agent': 'site-build'}
    if os.environ.get('GITHUB_TOKEN'):
        head['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=30) as r:
            return r.read().decode('utf-8')
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def load(repo, data):
    """Published releases, newest first, and the text of CHANGELOG.md."""
    if data:
        def read(name):
            path = os.path.join(data, name)
            return open(path, encoding='utf-8').read() if os.path.exists(path) else None
        releases, log = read(repo + '.releases.json'), read(repo + '.md')
    else:
        api = 'https://api.github.com/repos/%s/%s/' % (OWNER, repo)
        releases = fetch(api + 'releases?per_page=100', 'application/vnd.github+json')
        log = fetch(api + 'contents/CHANGELOG.md', 'application/vnd.github.raw+json') if releases else None
    found = [r for r in json.loads(releases or '[]') if not r['draft'] and not r['prerelease']]
    found.sort(key=lambda r: number(r['tag_name']), reverse=True)
    return found, log or ''


def number(version):
    return tuple(int(n) for n in re.findall(r'\d+', version))


def name(release):
    return release['tag_name'].lstrip('vV')


def day(iso):
    d = datetime.date(*map(int, iso[:10].split('-')))
    return '%d %s %d' % (d.day, MONTHS[d.month - 1], d.year)


def size(count):
    return '%.1f MB' % (count / 1e6)


# ---- the little bit of Markdown the change logs use

def inline(text):
    text = html.escape(text.strip(), quote=True)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    return re.sub(r'\[([^\]]+)\]\((https://[^\s)]+)\)', r'<a href="\2">\1</a>', text)


def markdown(text):
    """Headings, paragraphs and lists, one level of nesting."""
    blocks = []   # [kind, text]; a line that starts nothing new goes on with the one before
    for line in text.splitlines():
        item = re.match(r'(\s*)[-*]\s+(.*)', line)
        if not line.strip():
            blocks.append(['gap', ''])
        elif line.startswith('#'):
            blocks.append(['h', line.lstrip('# ')])
        elif item:
            blocks.append(['sub' if len(item.group(1)) >= 2 else 'li', item.group(2)])
        elif blocks and blocks[-1][0] != 'gap' and blocks[-1][0] != 'h':
            blocks[-1][1] += ' ' + line.strip()
        else:
            blocks.append(['p', line])
    out, depth = [], 0
    for kind, text in blocks:
        if kind == 'gap':
            continue
        want = {'li': 1, 'sub': 2}.get(kind, 0)
        while depth > want:
            out.append('</ul>'); depth -= 1
        while depth < want:
            out.append('<ul>'); depth += 1
        out.append({'h': '<h4>%s</h4>', 'p': '<p class="intro">%s</p>'}.get(kind, '<li>%s</li>') % inline(text))
    return '\n'.join(out + ['</ul>'] * depth)


def sections(log):
    """(version or 'next', ISO date or '', text) for each '## ' heading of the change log."""
    parts = re.split(r'(?m)^## +(.+)$', log)
    for title, text in zip(parts[1::2], parts[2::2]):
        version = re.search(r'\d+(\.\d+)+', title)
        date = re.search(r'\d{4}-\d\d-\d\d', title)
        if version or 'unreleased' in title.lower():
            yield version.group() if version else 'next', date.group() if date else '', text


def change_log(releases, log):
    links = {name(r): r for r in releases}
    newest = number(name(releases[0]))
    entries = [e for e in sections(log) if re.search(r'\w', e[2])]
    known = set(e[0] for e in entries)
    for r in releases:   # a release the change log forgot shows its own notes
        if name(r) not in known:
            body = r['body'] or ''
            news = re.search(r"(?m)^## What's new.*$", body)
            entries.append((name(r), r['published_at'][:10], body[news.end():] if news else body))
    entries.sort(key=lambda e: (e[0] == 'next', number(e[0])), reverse=True)
    out = []
    for version, date, text in entries:
        release = links.get(version)
        waiting = version == 'next' or (not release and number(version) > newest)
        under = '<p class="dim">%s</p>' % ('Not released yet' if waiting else day(date) if date else '')
        if release:
            under += '<p><a href="%s">Release page</a></p>' % html.escape(release['html_url'], quote=True)
        out.append('<div class="rel"><div class="ver"><h3 class="light">%s</h3>%s</div><div class="what">\n%s\n</div></div>'
                   % (version, under, markdown(text)))
    return '\n\n'.join(out)


# ---- the page

def fill(page, key, value):
    start, end = '<!--%s-->' % key, '<!--/%s-->' % key
    if page.count(start) != page.count(end) or start not in page:
        raise SystemExit('index.html has no proper %s part' % key)
    return re.sub(re.escape(start) + '.*?' + re.escape(end), lambda m: value, page, flags=re.S)


def build(page, data=None):
    releases, log = load(W10, data)
    if not releases:
        raise SystemExit('no release of %s found' % W10)
    latest = releases[0]
    link = html.escape(latest['html_url'], quote=True)
    dates = dict((v, d) for v, d, _ in sections(log))
    files = latest['assets']
    apps = [a for a in files if re.search(r'\.appx(bundle)?$', a['name'], re.I)]
    own = [a for a in apps if not a['name'].startswith('Microsoft.')]
    extra = [a for a in apps if a['name'].startswith('Microsoft.')]
    cert = [a for a in files if a['name'].lower().endswith('.cer')]
    page = fill(page, 'w10-version', html.escape(name(latest)))
    page = fill(page, 'w10-date', day(dates.get(name(latest)) or latest['published_at']))
    page = re.sub(r'href="[^"]*" data-w10-release', lambda m: 'href="%s"' % link, page)
    if own:
        page = fill(page, 'w10-size', size(own[0]['size']) + (', plus %s of Microsoft files' % size(sum(a['size'] for a in extra)) if extra else ''))
        page = fill(page, 'w10-app', html.escape(own[0]['name']))
    if cert:
        page = fill(page, 'w10-cert', html.escape(cert[0]['name']))
    page = fill(page, 'w10-log', change_log(releases, log))
    print(W10, name(latest))

    releases, log = load(WP81, data)
    if releases:
        latest = releases[0]
        version = html.escape(name(latest))
        date = day(dict((v, d) for v, d, _ in sections(log)).get(name(latest)) or latest['published_at'])
        page = fill(page, 'wp81-intro', '')
        page = fill(page, 'wp81-fact', '<span>Version</span>%s, %s' % (version, date))
        page = fill(page, 'wp81-button', '<a class="go" href="%s">Download %s</a>' % (html.escape(latest['html_url'], quote=True), version))
        page = fill(page, 'wp81-log', change_log(releases, log))
        print(WP81, name(latest))
    else:
        print(WP81, 'has no public release, its part stays as written')
    return page


if __name__ == '__main__':
    out = sys.argv[1]
    data = sys.argv[sys.argv.index('--data') + 1] if '--data' in sys.argv else None
    page = build(open(os.path.join(HERE, 'index.html'), encoding='utf-8').read(), data)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'index.html'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(page)
    for f in ('style.css', 'site.js', 'privacy.html'):
        shutil.copy(os.path.join(HERE, f), out)
    shutil.copytree(os.path.join(HERE, 'img'), os.path.join(out, 'img'), dirs_exist_ok=True)
