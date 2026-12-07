"""One-time import of the old WordPress (Divi) ywamindia.org into content/.

    tools/fetch_wordpress.sh            # saves the old pages into design-src/wordpress/pages/ (while the old site is up)
    python3 tools/import_wordpress.py   # -> content/pages/*.json, content/uploads/, content/settings.json, content/redirects.json

Don't re-run after editing starts in the admin: it overwrites content/.
Needs: BeautifulSoup (pip install beautifulsoup4). Photos and PDFs are downloaded from ywamindia.org.
"""
import json, os, re, sys, urllib.parse, urllib.request
from bs4 import BeautifulSoup, NavigableString

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'design-src', 'wordpress', 'pages')
CONTENT = os.path.join(ROOT, 'content')
UP = os.path.join(CONTENT, 'uploads')
OLD = 'https://ywamindia.org'

# old address -> new page file (None = not carried over; see REDIRECTS)
PAGES = {
    'home': 'home', 'about-us': 'about-us', 'projects': 'projects', 'financials': 'financials', 'contact': 'contact',
    'covid-19': 'covid-19', 'ywam-india-disclaimer': 'ywam-india-disclaimer', 'street-children': 'street-children',
    'slum-work': 'slum-work', 'care-for-lepers': 'care-for-lepers', 'hiv-aids-care-program': 'hiv-aids-care-program',
    'get-involved': 'get-involved',
    'project--mahabalipuram-tamil-nadu': 'project--mahabalipuram-tamil-nadu', 'project--sathyasai-nagar-tamil-nadu': 'project--sathyasai-nagar-tamil-nadu',
    'project--navi-mumbai-maharashtra': 'project--navi-mumbai-maharashtra', 'project--goa': 'project--goa',
    'project--nasik-maharashtra': 'project--nasik-maharashtra',
}
REDIRECTS = [
    ('/project/333/', '/covid-19/'), ('/project_category/tamil-nadu/', '/covid-19/'), ('/project_category/maharashtra/', '/covid-19/'),
    ('/project_category/goa/', '/covid-19/'), ('/donation-confirmation/', '/donations/donate/'), ('/donation-failed/', '/donations/donate/'),
    ('/donor-dashboard/', '/donations/donate/'), ('/donate/', '/donations/donate/'), ('/donations/', '/donations/donate/'),
    ('/project/', '/covid-19/'), ('/disclaimer/', '/ywam-india-disclaimer/'), ('/about/', '/about-us/'),
]

FETCHED = {}
def fetch(u, sub=''):
    """Download a file from the old site once; returns its uploads/ path."""
    u = urllib.parse.urljoin(OLD + '/', u.strip().strip('"\''))
    if u in FETCHED: return FETCHED[u]
    p = urllib.parse.urlparse(u)
    if p.netloc not in ('ywamindia.org', 'www.ywamindia.org'): return None
    name = urllib.parse.unquote(os.path.basename(p.path))
    name = re.sub(r'[^A-Za-z0-9._-]+', '-', name).strip('-')
    # WordPress's resized copies (x-300x200.jpg) -> the original
    orig = re.sub(r'-\d+x\d+(\.\w+)$', r'\1', p.path)
    rel = 'uploads/' + (sub + '/' if sub else '') + re.sub(r'-\d+x\d+(\.\w+)$', r'\1', name)
    dest = os.path.join(CONTENT, rel)
    if not os.path.exists(dest):
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        for cand in (OLD + urllib.parse.quote(orig), OLD + urllib.parse.quote(p.path)):
            try:
                with urllib.request.urlopen(urllib.request.Request(cand, headers={'User-Agent': 'Mozilla/5.0 site-import'}), timeout=60) as r:
                    open(dest, 'wb').write(r.read())
                break
            except Exception as e:
                err = e
        else:
            print('could not download', u, err, file=sys.stderr); FETCHED[u] = None; return None
    FETCHED[u] = rel
    return rel

def link(href):
    href = (href or '').strip()
    if not href or href == '#': return ''
    if href.startswith(('mailto:', 'tel:')): return href
    p = urllib.parse.urlparse(href)
    if p.netloc in ('ywamindia.org', 'www.ywamindia.org'):
        if '/wp-content/uploads/' in p.path and re.search(r'\.(pdf|docx?|xlsx?)$', p.path, re.I):
            rel = fetch(href, 'files')
            return '/' + rel if rel else href
        if '/wp-content/' in p.path:
            rel = fetch(href)
            return '/' + rel if rel else ''
        return p.path or '/'
    return href

TEXT_TAGS = {'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'strong', 'b', 'em', 'i', 'u', 'a', 'br', 'ul', 'ol', 'li', 'blockquote'}
def clean_html(el, align=None):
    """Divi text -> the site's rich text (p, h1-h4, strong, em, u, a, br, lists)."""
    def walk(n):
        if isinstance(n, NavigableString):
            return re.sub(r'\s+', ' ', str(n)).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        if n.name in ('script', 'style', 'img', 'noscript'): return ''
        inner = ''.join(walk(c) for c in n.children)
        t = n.name
        if t in ('h5', 'h6'): t = 'h4'
        if t not in TEXT_TAGS:
            return inner if t not in ('div', 'section') else inner
        if t == 'br': return '<br>'
        if t == 'a':
            h = link(n.get('href'))
            tgt = ' target="_blank"' if n.get('target') == '_blank' else ''
            return '<a href="%s"%s>%s</a>' % (h, tgt, inner) if h else inner
        cls = ''
        if t in ('p', 'h1', 'h2', 'h3', 'h4'):
            st = (n.get('style') or '') + ' ' + ' '.join(n.get('class') or [])
            a = 'center' if 'center' in st else 'right' if 'text-align: right' in st else align
            if a in ('center', 'right'): cls = ' class="ta-%s"' % a
            if not inner.strip(): return ''
        return '<%s%s>%s</%s>' % (t, cls, inner.strip() if t in ('p', 'li', 'h1', 'h2', 'h3', 'h4') else inner, t)
    out = re.sub(r'[\ue000-\uf8ff]', '', ''.join(walk(c) for c in el.children)).strip()
    out = re.sub(r'<(p|h\d)[^>]*>\s*</\1>', '', out)
    if out and not re.match(r'^<(p|h\d|ul|ol|blockquote)', out):
        out = '<p%s>%s</p>' % (' class="ta-%s"' % align if align in ('center', 'right') else '', out)
    return out

def link_heading(h, href):
    """A clickable box on the old site: link its first heading (or its text) instead."""
    if not href or '<a ' in h: return h
    out, n = re.subn(r'<(h\d)([^>]*)>(.*?)</\1>', lambda m: '<%s%s><a href="%s">%s</a></%s>' % (m.group(1), m.group(2), href, m.group(3), m.group(1)), h, count=1)
    return out

def align_of(mod):
    for c in mod.get('class', []):
        m = re.match(r'et_pb_text_align_(center|right|left)$', c)
        if m: return m.group(1)
    return None

def num(cls, prefix):
    for c in cls:
        if re.match(prefix + r'_\d+$', c): return c
    return None

class Page:
    def __init__(self, name):
        raw = open(os.path.join(SRC, name + '.html'), encoding='utf-8').read()
        self.s = BeautifulSoup(raw, 'html.parser')
        css = ' '.join(t.get_text() for t in self.s.find_all('style'))
        # Divi keeps some of each page's styles in separate (deferred) files: design-src/wordpress/css/
        for u in sorted(set(re.findall(r"https://ywamindia\.org/wp-content/et-cache/[^\"']*\.css[^\"']*", raw))):
            f = os.path.join(ROOT, 'design-src', 'wordpress', 'css', re.sub(r'[/?=]', '_', u.split('/et-cache/', 1)[1]))
            if os.path.exists(f): css += ' ' + open(f, encoding='utf-8', errors='replace').read()
        self.bg = {}
        for m in re.finditer(r'\.(et_pb_[a-z_]+_\d+)(?:\.[a-z_]+)?[^{}]*\{[^}]*?background-image:[^}]*?url\(([^)]+)\)', css):
            self.bg.setdefault(m.group(1), m.group(2).strip('"\''))
        self.tone = {}
        for m in re.finditer(r'\.(et_pb_section_\d+)(?:\.et_pb_section)?\{[^}]*?background-color:\s*(#[0-9a-fA-F]{6})', css):
            t = {'#d9d5ca': 'sand', '#c3402e': 'red'}.get(m.group(2).lower())
            if not t and m.group(2).lower() not in ('#ffffff', '#fff'):
                r, g, b = (int(m.group(2)[i:i + 2], 16) for i in (1, 3, 5))
                t = 'dark' if r + g + b < 200 else None
            if t: self.tone.setdefault(m.group(1), t)
        self.css = css
        self.links = {}
        m = re.search(r'et_link_options_data\s*=\s*(\[.*?\]);', raw)
        if m:
            for d in json.loads(m.group(1)): self.links[d['class']] = d['url']

    def bg_of(self, el):
        par = el.find(class_='et_parallax_bg', recursive=True)
        if par and par.get('data-bg') and par.find_parent(class_='et_pb_section') is el: return fetch(par['data-bg'])
        k = num(el.get('class', []), r'et_pb_(?:section|column|row|text|image|blurb)')
        return fetch(self.bg[k]) if k and k in self.bg else None

    def link_of(self, el):
        k = num(el.get('class', []), r'et_pb_(?:column|text|blurb|image)')
        return link(self.links.get(k)) if k else ''

    def modules(self, col):
        items = []
        for mod in col.find_all(class_='et_pb_module', recursive=True):
            if mod.find_parent(class_='et_pb_module'): continue
            items += self.module(mod)
        return items

    def module(self, mod):
        cls = mod.get('class', [])
        al = align_of(mod)
        if 'et_pb_text' in cls:
            inner = mod.select_one('.et_pb_text_inner') or mod
            h = clean_html(inner, al)
            if not h: return []
            return [{'t': 'text', 'html': link_heading(h, self.link_of(mod))}]
        if 'et_pb_button_module_wrapper' in cls or 'et_pb_button' in cls:
            a = mod if mod.name == 'a' else mod.find('a')
            if not a: return []
            al = 'right' if 'et_pb_button_alignment_right' in cls else 'left' if 'et_pb_button_alignment_left' in cls else 'center'
            it = {'t': 'button', 'text': a.get_text(strip=True), 'url': link(a.get('href')), 'size': 'medium', 'align': al}
            k = num(a.get('class', []), r'et_pb_button')
            if k and re.search(r'\.' + k + r'\{[^}]*background-color:\s*#ffffff', self.css): it['style'] = 'outline'
            return [it]
        if 'et_pb_divider' in cls:
            return [{'t': 'line'}]
        if 'et_pb_image' in cls:
            img = mod.find('img')
            src = (img.get('data-src') or img.get('src')) if img else None
            rel = fetch(src) if src and not src.startswith('data:') else self.bg_of(mod)
            if not rel: return []
            it = {'t': 'image', 'src': rel, 'alt': (img.get('alt') if img else '') or ''}
            a = mod.find('a')
            if a and a.get('href'): it['link'] = link(a['href'])
            return [it]
        if 'et_pb_gallery' in cls:
            imgs = []
            for i in mod.find_all('img'):
                src = i.get('data-src') or i.get('src')
                a = i.find_parent('a')
                if a and a.get('href') and '/wp-content/' in a['href']: src = a['href']
                rel = fetch(src) if src and not src.startswith('data:') else None
                if rel and rel not in [x['src'] for x in imgs]: imgs.append({'t': 'image', 'src': rel, 'alt': i.get('alt') or '', 'ratio': 67})
            rows = []
            for k in range(0, len(imgs), 4):
                rows.append({'t': 'row', 'cols': [{'span': 3, 'items': [x]} for x in imgs[k:k + 4]]})
            return rows
        if 'et_pb_accordion' in cls:
            out = []
            for tg in mod.select('.et_pb_toggle'):
                title = tg.select_one('.et_pb_toggle_title')
                body = tg.select_one('.et_pb_toggle_content')
                out.append('<h3>%s</h3>%s' % (title.get_text(' ', strip=True) if title else '', clean_html(body) if body else ''))
            return [{'t': 'text', 'html': ''.join(out)}] if out else []
        if 'et_pb_contact_form_container' in cls or 'et_pb_contact_form' in cls:
            fields = []
            for f in mod.select('input[type=text], input[type=email], textarea'):
                lab = f.get('placeholder') or f.get('data-original_id') or 'Field'
                typ = 'textarea' if f.name == 'textarea' else 'email' if 'email' in (f.get('data-field_type') or f.get('type') or '').lower() or 'mail' in lab.lower() else 'text'
                fields.append({'type': typ, 'label': lab, 'required': f.get('data-required_mark') == 'required'})
            btn = mod.find('button')
            return [{'t': 'form', 'name': 'Contact form', 'fields': fields, 'button': btn.get_text(strip=True) if btn else 'Send',
                     'thanks': 'Thanks for contacting us'}]
        if 'et_pb_number_counter' in cls:
            title = mod.select_one('.title')
            v = mod.get('data-number-value', '')
            sep = mod.get('data-number-separator', '')
            if sep and v.isdigit(): v = '{:,}'.format(int(v)).replace(',', sep)
            return [{'t': 'text', 'html': '<h2 class="ta-center">%s</h2><p class="ta-center">%s</p>' % (v, title.get_text(strip=True) if title else '')}]
        if 'et_pb_blurb' in cls:
            inner = mod.select_one('.et_pb_blurb_content') or mod
            h = clean_html(inner, al)
            if not h: return []
            return [{'t': 'text', 'html': link_heading(h, self.link_of(mod))}]
        if 'et_pb_filterable_portfolio' in cls:
            return []  # handled as the page's project list
        txt = mod.get_text(' ', strip=True)
        if txt: print('  unhandled module', [c for c in cls if c.startswith('et_pb_')][:3], txt[:60], file=sys.stderr)
        return []

    def column(self, col):
        items = self.modules(col)
        bg = self.bg_of(col)
        href = self.link_of(col)
        k = num(col.get('class', []), r'et_pb_column')
        m = k and re.search(r'\.' + k + r'\{[^}]*?background-color:\s*(#[0-9a-fA-F]{6})', self.css)
        tone = {'#efa30c': 'orange', '#c3402e': 'red', '#d9d5ca': 'sand'}.get(m.group(1).lower()) if m else None
        if bg and items and all(i['t'] == 'text' for i in items):
            cap = re.sub(r'<a href="[^"]*">(.*?)</a>', r'\1', ''.join(i['html'] for i in items)) if href else ''.join(i['html'] for i in items)
            only_title = not re.search(r'<p', cap)
            it = {'t': 'image', 'src': bg, 'alt': re.sub('<[^>]+>', ' ', cap).split('  ')[0].strip()[:80],
                  'layout': 'poster' if only_title else 'card', 'ratio': 125, 'caption': cap}
            if only_title: del it['ratio']
            if href: it['link'] = href
            return [it]
        if tone and items and all(i['t'] == 'text' for i in items):
            h = link_heading(''.join(re.sub(r'<a href="[^"]*">(.*?)</a>', r'\1', i['html']) for i in items), href)
            return [{'t': 'text', 'html': h, 'tone': tone}]
        if bg and not items:
            return [{'t': 'image', 'src': bg, 'alt': '', 'ratio': 125}]
        if href and items and not any('<a ' in (i.get('html') or '') for i in items):
            items.append({'t': 'button', 'text': 'Learn more', 'url': href, 'size': 'small', 'align': 'center'})
        return items

    def rows(self, sec):
        items = []
        for row in sec.select('.et_pb_row, .et_pb_fullwidth_header'):
            if row.find_parent(class_='et_pb_row'): continue
            cols = row.find_all(class_='et_pb_column', recursive=False)
            spans = []
            for c in cols:
                m = next((re.match(r'et_pb_column_(\d)_(\d)$', x) for x in c['class'] if re.match(r'et_pb_column_\d_\d$', x)), None)
                spans.append(round(12 * int(m.group(1)) / int(m.group(2))) if m else 12)
            parts = [self.column(c) for c in cols]
            if len(cols) == 1:
                items += parts[0]
            elif any(parts):
                # an empty column next to content is spacing on the old site (kept as an empty column)
                items.append({'t': 'row', 'cols': [{'span': s, 'items': p} for s, p in zip(spans, parts)]})
        return items

def page_json(name):
    pg = Page(name)
    s = pg.s
    title = (s.title.get_text() if s.title else '').split('|')[0].strip()
    desc = (s.find('meta', attrs={'name': 'description'}) or {}).get('content', '') if s.find('meta', attrs={'name': 'description'}) else ''
    art = s.select_one('#main-content')
    secs = [x for x in art.select('.et_pb_section') if not x.find_parent(class_='et_pb_section')]
    out = {'path': '/' if name == 'home' else '/' + name.replace('--', '/') + '/', 'title': title, 'description': desc,
           'type': 'index' if name == 'home' else 'page', 'sections': []}
    for i, sec in enumerate(secs):
        items = pg.rows(sec)
        sid = 'intro' if i == 0 else 'main' if i == 1 else 's%d' % i
        o = {'id': sid}
        bg = pg.bg_of(sec)
        if bg: o['background'] = {'src': bg, 'focus': '0.5,0.5'}
        k = num(sec.get('class', []), r'et_pb_section')
        if k in pg.tone: o['tone'] = pg.tone[k]
        o['items'] = items
        if items or bg: out['sections'].append(o)
    # the COVID-19 page's filterable project grid -> a list of project pages
    fp = art.select_one('.et_pb_filterable_portfolio')
    if fp:
        out['type'] = 'list'
        out['heading'] = 'Relief projects'
        out['posts'] = []
        for p in fp.select('.et_pb_portfolio_item'):
            a = p.find('a'); img = p.find('img'); h = p.select_one('.et_pb_module_header, h2, h3')
            if not a: continue
            src = img.get('data-src') or img.get('src') if img else None
            out['posts'].append({'title': h.get_text(strip=True) if h else '', 'url': link(a['href']),
                                 'image': fetch(src) if src and not src.startswith('data:') else '', 'excerpt': ''})
    return out

def settings():
    s = BeautifulSoup(open(os.path.join(SRC, 'home.html'), encoding='utf-8').read(), 'html.parser')
    nav = []
    for a in s.select('#top-menu > li > a'):
        if 'donat' in a['href']: continue  # shown as the red Donate button instead
        nav.append({'label': a.get_text(strip=True), 'url': link(a['href'])})
    logo = s.select_one('#logo')
    logo_rel = fetch(logo.get('data-src') or logo.get('src')) if logo else ''
    cols = []
    for w in s.select('#footer-widgets .footer-widget'):
        h = ''
        for blk in w.select('.et_pb_widget'):
            t = blk.select_one('.title, h4')
            body = blk.select_one('.textwidget') or blk
            h += ('<h4>%s</h4>' % t.get_text(strip=True) if t else '') + clean_html(body).replace('<h4>%s</h4>' % (t.get_text(strip=True) if t else '§'), '')
        if h.strip(): cols.append({'html': h})
    phone = s.select_one('#et-info-phone'); email = s.select_one('#et-info-email')
    fav = s.find('link', rel='icon')
    return {
        'site_title': 'Youth With A Mission India',
        'tagline': 'Serving Where Needed The Most',
        'description': (s.find('meta', attrs={'name': 'description'}) or {}).get('content', '') if s.find('meta', attrs={'name': 'description'}) else '',
        'logo': logo_rel,
        'phone': phone.get_text(strip=True) if phone else '',
        'email': email.get_text(strip=True) if email else '',
        'nav': nav,
        'donate_label': 'Donate', 'donate_url': '/donations/donate/',
        'footer_cols': cols,
        'footer_links': [],
        'footer_note': 'Designed with ❤️ by samueltech',
        'form_email': '',
        'analytics_cloudflare_token': '',
        'analytics_ga4_id': '',
    }

def main():
    os.makedirs(os.path.join(CONTENT, 'pages'), exist_ok=True)
    os.makedirs(UP, exist_ok=True)
    for src, dst in PAGES.items():
        print('page', src, file=sys.stderr)
        pj = page_json(src)
        json.dump(pj, open(os.path.join(CONTENT, 'pages', dst + '.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    st = settings()
    json.dump(st, open(os.path.join(CONTENT, 'settings.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'redirects': [{'from': a, 'to': b} for a, b in REDIRECTS]}, open(os.path.join(CONTENT, 'redirects.json'), 'w'), indent=1)
    print('done: %d pages, %d files' % (len(PAGES), len([v for v in FETCHED.values() if v])), file=sys.stderr)

if __name__ == '__main__':
    main()
