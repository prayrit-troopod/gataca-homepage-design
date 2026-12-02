"""Scrape every gataca.in product into products-data.js for the PDP template.
Public pages only (products/<handle>.json + products/<handle>). Output: window.GATACA_PRODUCTS = {handle: {...}}"""
import json, re, os, time, urllib.request, urllib.parse
from bs4 import BeautifulSoup

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'products-data.js')
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache')   # raw store pages (git-ignored)
os.makedirs(CACHE, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0'}

HANDLES = [  # same set + order as the home page row (Gataca26 challenge left out)
    'biosolve-berberine', 'tmg-trimethylglycine', 'super-loop-5-in-1-advanced-antioxidant-support',
    'iron-bisglycinate-not-all-iron-supplements-are-created-equal', 'liposomal-vitamin-c', 'trans-resveratrol',
    'magnesium-bisglycinate-better-sleep-more-recovery-more-life-worlds-1-magnesium-chelate-brand-albion®-traacs®',
    'clear-creatine-taurine', 'creatine', 'trans-resveratrol-500', 'dear-delhi-daily-respiratory-support-gataca']
# local card images already in the repo (bottle on white), keyed by handle
CARD_IMG = {
    'biosolve-berberine': 'product-bisolve-berberine', 'tmg-trimethylglycine': 'product-tmg',
    'super-loop-5-in-1-advanced-antioxidant-support': 'product-super-loop',
    'iron-bisglycinate-not-all-iron-supplements-are-created-equal': 'product-iron-bisglycinate',
    'liposomal-vitamin-c': 'product-liposomal-vitamin-c', 'trans-resveratrol': 'product-trans-resveratrol',
    HANDLES[6]: 'product-magnesium-bisglycinate', 'clear-creatine-taurine': 'product-clear-creatine-taurine',
    'creatine': 'product-creatine-monohydrate', 'trans-resveratrol-500': 'product-pure-trans-resveratrol',
    'dear-delhi-daily-respiratory-support-gataca': 'product-dear-delhi'}

def get(url, name):
    p = os.path.join(CACHE, name)
    if os.path.exists(p):
        return open(p, encoding='utf-8').read()
    s = urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(url, safe=':/?=&'), headers=UA), timeout=60).read().decode('utf-8', 'ignore')
    open(p, 'w', encoding='utf-8').write(s); time.sleep(0.6)
    return s

ALLOWED = {'p', 'ul', 'ol', 'li', 'strong', 'b', 'em', 'i', 'br'}
def clean_html(node):
    """keep simple rich text only; drop attributes, empty paragraphs, scripts"""
    if node is None: return ''
    node = BeautifulSoup(str(node), 'html.parser')
    for t in node(['script', 'style', 'img', 'svg', 'iframe', 'video']): t.decompose()
    for t in node.find_all(True):
        if t.name not in ALLOWED: t.unwrap()
        else: t.attrs = {}
    h = re.sub(r'\s+', ' ', str(node)).replace('&nbsp;', ' ')
    h = re.sub(r'<p>\s*(<br/?>\s*)*</p>', '', h)
    return h.strip()

def txt(n): return re.sub(r'\s+', ' ', n.get_text(' ', strip=True)).strip() if n else ''
def img_src(n):
    s = n.get('src') or ''
    s = s.split('&width=')[0]
    return ('https:' + s) if s.startswith('//') else s

data = {}
for h in HANDLES:
    slug = re.sub(r'[^a-z0-9-]', '', h)[:60]
    pj = json.loads(get('https://gataca.in/products/%s.json' % h, slug + '.json'))['product']
    html = get('https://gataca.in/products/%s' % h, slug + '.html')
    soup = BeautifulSoup(html, 'html.parser')

    title_full = pj['title'].strip()
    parts = [x.strip() for x in title_full.split('|') if x.strip()]
    name = parts[0]
    subtitle = ' | '.join(parts[1:3])

    opts = [o['name'] for o in pj['options']]
    variants = []
    for v in pj['variants']:
        vo = {'id': str(v['id']), 'title': v['title'], 'price': round(float(v['price'])),
              'was': round(float(v['compare_at_price'])) if v.get('compare_at_price') else None,
              'options': [v.get('option1'), v.get('option2'), v.get('option3')][:len(opts)]}
        if vo['was'] is not None and vo['was'] <= vo['price']: vo['was'] = None   # store has a few compare<price rows
        variants.append(vo)

    # rating (Judge.me preview badge)
    m = re.search(r"data-average-rating='([\d.]+)'[^>]*data-number-of-reviews='(\d+)'", html)
    rating = {'avg': float(m.group(1)), 'count': int(m.group(2))} if m else None
    if rating and rating['count'] == 0: rating = None
    trust = ''
    tm = soup.find(string=re.compile(r'Trusted by'))
    if tm: trust = re.sub(r'\s+', ' ', tm).strip()

    # sold out = no available variant on the product page (products.json has no availability) -> read the page's JSON
    avail = re.findall(r'"available":(true|false)', html[:400000])
    sold_out = bool(avail) and 'true' not in avail

    # key benefits: first check-list under the product form
    benefits = [txt(li) for li in (soup.select_one('ul.check-list') or BeautifulSoup('', 'html.parser')).find_all('li')]

    # description tabs
    tabs = []
    for btn in soup.select('.product-tabs__header .product-tabs__tab'):
        label = txt(btn)
        tid = btn.get('data-tab')
        if not tid: continue   # FAQ link-tab
        panel = soup.find(id=tid)
        if not panel: continue
        body = clean_html(panel.select_one('.rte'))
        usps = [txt(x) for x in panel.select('.product-usp-wrapper .item-content')]
        icons = [{'img': img_src(b.find('img')), 'label': txt(b.find('h6'))} for b in panel.select('.iconBlock') if b.find('img')]
        if body or usps or icons:
            tabs.append({'label': label, 'html': body, 'points': usps, 'icons': icons})

    # FAQ (For the avidly curious)
    faqs = []
    fs = soup.find(id='faq_section')
    if not fs:   # some pages (e.g. Trans-Resveratrol) use a different section: find it by its heading
        hd = soup.find(lambda t: t.name in ('h2', 'h3') and 'avidly curious' in txt(t).lower())
        fs = hd.find_parent(class_=re.compile(r'\bsection\b')) if hd else None
    if not tabs and pj.get('body_html'):   # no tab block on the page: use the product description
        tabs.append({'label': 'Description', 'html': clean_html(BeautifulSoup(pj['body_html'], 'html.parser')), 'points': [], 'icons': []})
    if fs:
        for d in fs.select('details'):
            q = txt(d.select_one('summary h2, summary h3, summary'))
            a = clean_html(d.select_one('.accordion-details__content'))
            if q and a: faqs.append({'q': q, 'a': a})

    # must read: heading + intro + collage tabs (Why/What/Who/When), each with image + text
    must = None
    mh = soup.find(lambda t: t.name in ('h2', 'h3') and re.search(r'must[- ]read', txt(t), re.I))
    if mh:
        intro_node = mh.find_parent(class_=re.compile('rich-text'))
        intro = clean_html(intro_node.select_one('.rich-text__text')) if intro_node else ''
        ct = mh.find_next(class_=re.compile('section--collage-tabs'))
        mtabs = []
        if ct:
            names = [txt(b) for b in ct.select('.tabs__tab')]
            for i, c in enumerate(ct.select('.tabs__content')):
                im = c.select_one('.collage-tab__image img')
                textn = c.select_one('.rte') or c
                body = clean_html(textn)
                mtabs.append({'label': names[i] if i < len(names) else 'Tab %d' % (i + 1),
                              'img': img_src(im) if im else '', 'html': body})
        must = {'heading': txt(mh), 'intro': intro, 'tabs': [t for t in mtabs if t['html']]}
        if not must['tabs']: must = None

    # comparison table, if the page has one
    compare = None
    tbl = soup.find('table')
    if tbl:
        rows = [[txt(c) for c in tr.find_all(['th', 'td'])] for tr in tbl.find_all('tr')]
        rows = [r for r in rows if len(r) >= 3 and any(r)]
        if len(rows) >= 3: compare = {'head': rows[0][:3], 'rows': [r[:3] for r in rows[1:]]}

    data[h] = {
        'handle': h, 'name': name, 'subtitle': subtitle, 'title_full': title_full,
        'images': [i['src'] for i in pj['images']],
        'card_img': 'images/%s.jpg' % CARD_IMG.get(h, 'product-tmg'),
        'options': opts, 'variants': variants, 'sold_out': sold_out,
        'rating': rating, 'trust': trust, 'benefits': benefits,
        'tabs': tabs, 'faqs': faqs, 'must': must, 'compare': compare,
        'url': 'https://gataca.in/products/' + h,
    }
    print('%-28s opts=%s variants=%d imgs=%d benefits=%d tabs=%s faqs=%d must=%s compare=%s rating=%s sold_out=%s' % (
        name[:28], opts, len(variants), len(pj['images']), len(benefits), [t['label'] for t in tabs], len(faqs),
        must and len(must['tabs']), compare and len(compare['rows']), rating, sold_out))

with open(OUT, 'w', encoding='utf-8') as f:
    f.write('/* Product data for pdp.html, scraped from gataca.in public product pages (%s).\n'
            '   Regenerate with scrape_products.py; edit by hand only for copy fixes. */\n' % time.strftime('%d %b %Y'))
    f.write('window.GATACA_PRODUCTS = ')
    json.dump(data, f, ensure_ascii=False, indent=1)
    f.write(';\n')
print('wrote', OUT, os.path.getsize(OUT))
