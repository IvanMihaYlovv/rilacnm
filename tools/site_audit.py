"""Launch audit crawler: walks every page reachable from the home pages and the sitemap of a running
site and reports SEO, link, image and header problems.

    python tools/site_audit.py http://127.0.0.1:8765        (the preview server, see preview_server.py)

Only the standard library; the preview server needs the X-Forwarded-Proto header, which is sent.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765').rstrip('/')
HEADERS = {'X-Forwarded-Proto': 'https', 'User-Agent': 'rilacnm-audit'}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


opener = urllib.request.build_opener(_NoRedirect)


def fetch(url, method='GET', tries=3):
    req = urllib.request.Request(url, headers=HEADERS, method=method)
    try:
        with opener.open(req, timeout=60) as r:
            return r.status, dict(r.headers), r.read() if method == 'GET' else b''
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read() if method == 'GET' else b''
    except OSError as e:
        if tries > 1:
            return fetch(url, method, tries - 1)
        return f'ERR {e.__class__.__name__}', {}, b''


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self._in_title = '', False
        self.meta, self.links, self.imgs, self.alternates = {}, [], [], {}
        self.canonical = None
        self.h1 = 0
        self._h1 = False
        self.h1_text = ''
        self.lang = None
        self.jsonld, self._in_ld, self._ld = [], False, ''
        self.ids = defaultdict(int)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids[a['id']] += 1
        if tag == 'html':
            self.lang = a.get('lang')
        elif tag == 'title':
            self._in_title = True
        elif tag == 'meta':
            k = a.get('name') or a.get('property')
            if k:
                self.meta[k] = a.get('content', '')
        elif tag == 'link':
            rel = a.get('rel', '')
            if rel == 'canonical':
                self.canonical = a.get('href')
            elif rel == 'alternate' and a.get('hreflang'):
                self.alternates[a['hreflang']] = a.get('href')
            elif a.get('href'):
                self.links.append(('link', a['href']))
        elif tag == 'a' and a.get('href'):
            self.links.append(('a', a['href']))
        elif tag in ('img', 'source'):
            if tag == 'img':
                self.imgs.append(a)
            for src in [a.get('src')] + [s.strip().split(' ')[0] for s in (a.get('srcset') or '').split(',')]:
                if src:
                    self.links.append(('img', src))
        elif tag == 'script':
            if a.get('type') == 'application/ld+json':
                self._in_ld, self._ld = True, ''
            elif a.get('src'):
                self.links.append(('script', a['src']))
        elif tag == 'h1':
            self.h1 += 1
            self._h1 = True

    def handle_endtag(self, tag):
        if tag == 'title':
            self._in_title = False
        elif tag == 'script' and self._in_ld:
            self._in_ld = False
            self.jsonld.append(self._ld)
        elif tag == 'h1':
            self._h1 = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._in_ld:
            self._ld += data
        if self._h1:
            self.h1_text += data


def main():
    start = [BASE + '/', BASE + '/en/']
    status, _, body = fetch(BASE + '/sitemap.xml')
    sitemap = re.findall(r'<loc>([^<]+)</loc>', body.decode()) if status == 200 else []
    site_host = urlparse(sitemap[0]).netloc if sitemap else None
    queue = start + [BASE + urlparse(u).path for u in sitemap]
    seen, pages, problems = set(), {}, defaultdict(list)
    checked_assets = {}
    titles, descs = defaultdict(list), defaultdict(list)
    while queue:
        url = queue.pop(0).split('#')[0]
        if url in seen:
            continue
        seen.add(url)
        st, hd, body = fetch(url)
        path = urlparse(url).path
        if st in (301, 302):
            loc = hd.get('Location', '')
            target = BASE + urlparse(urljoin(url, loc)).path
            if target not in seen:
                queue.append(target)
            continue
        if st != 200:
            problems['broken page'].append(f'{st} {path}')
            continue
        if 'text/html' not in hd.get('Content-Type', ''):
            continue
        p = Page()
        p.feed(body.decode('utf-8', 'replace'))
        pages[path] = p
        t = ' '.join(p.title.split())
        d = p.meta.get('description', '')
        titles[t].append(path)
        descs[d].append(path)
        if not t:
            problems['no title'].append(path)
        elif len(t) > 65:
            problems['long title (>65)'].append(f'{len(t)} {path} | {t}')
        if not d:
            problems['no meta description'].append(path)
        elif len(d) > 165 or len(d) < 70:
            problems['description length (70-165)'].append(f'{len(d)} {path} | {d}')
        if p.h1 != 1:
            problems['h1 count != 1'].append(f'{p.h1} {path}')
        if not p.canonical:
            problems['no canonical'].append(path)
        elif site_host and urlparse(p.canonical).netloc != site_host:
            problems['canonical host'].append(f'{path} -> {p.canonical}')
        robots = p.meta.get('robots', '')
        if 'noindex' in robots and path not in ('/404/',):
            problems['noindex'].append(path)
        if not ({'bg', 'en'} <= set(p.alternates)):
            problems['missing hreflang'].append(f'{path} {sorted(p.alternates)}')
        if not p.meta.get('og:image'):
            problems['no og:image'].append(path)
        if p.lang not in ('bg', 'en'):
            problems['html lang'].append(f'{p.lang} {path}')
        if (p.lang == 'en') != path.startswith('/en/'):
            problems['lang/url mismatch'].append(f'{p.lang} {path}')
        for ld in p.jsonld:
            try:
                json.loads(ld)
            except ValueError as e:
                problems['bad JSON-LD'].append(f'{path} {e}')
        for i, n in p.ids.items():
            if n > 1:
                problems['duplicate id'].append(f'{path} #{i} x{n}')
        for img in p.imgs:
            if 'alt' not in img:
                problems['img without alt'].append(f'{path} {img.get("src")}')
            # An <img> with no src (the lightbox, filled in on click) takes no room until it has one.
            if img.get('src') and not (img.get('width') and img.get('height')):
                problems['img without width/height (layout shift)'].append(f'{path} {img.get("src")}')
        for kind, href in p.links:
            full = urljoin(url, href)
            u = urlparse(full)
            if u.scheme not in ('http', 'https') or (u.netloc and u.netloc != urlparse(BASE).netloc
                                                     and u.netloc != site_host):
                continue
            local = BASE + u.path + (('?' + u.query) if u.query else '')
            if kind == 'a' and not re.search(r'\.(pdf|jpg|png|webp|zip)$', u.path) and '/admin' not in u.path:
                if local not in seen:
                    queue.append(local)
            else:
                if local not in checked_assets:
                    checked_assets[local] = fetch(local, 'HEAD')[0]
                if checked_assets[local] != 200:
                    problems['broken asset/link'].append(f'{checked_assets[local]} {u.path} (on {path})')
    for t, ps in titles.items():
        if len(ps) > 1:
            problems['duplicate title'].append(f'{t} <- {ps}')
    for d, ps in descs.items():
        if d and len(ps) > 1:
            problems['duplicate description'].append(f'{d[:60]}… <- {ps}')
    in_sitemap = {urlparse(u).path for u in sitemap}
    for path in pages:
        if path not in in_sitemap and 'noindex' not in pages[path].meta.get('robots', ''):
            problems['page not in sitemap'].append(path)
    # headers and special files
    st, hd, _ = fetch(BASE + '/')
    for h in ('Content-Security-Policy', 'X-Content-Type-Options', 'Referrer-Policy', 'X-Frame-Options',
              'Permissions-Policy', 'Strict-Transport-Security'):
        if h not in hd:
            problems['missing security header'].append(h)
    for path, want in (('/robots.txt', 200), ('/sitemap.xml', 200), ('/nyama-takava-stranitsa/', 404),
                       ('/favicon.ico', 301)):   # a permanent redirect to the real icon
        st = fetch(BASE + path)[0]
        if st != want:
            problems['special file'].append(f'{path}: {st}, expected {want}')
    print(f'pages crawled: {len(pages)}, assets checked: {len(checked_assets)}, sitemap urls: {len(sitemap)}')
    for k, v in problems.items():
        print(f'\n## {k} ({len(v)})')
        for x in sorted(set(v))[:40]:
            print('  ', x)
    json.dump({'pages': sorted(pages), 'problems': problems}, open('.cache/audit.json', 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
