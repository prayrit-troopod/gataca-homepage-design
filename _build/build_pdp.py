import io, os
S = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(S) + '/'   # repo root (this file lives in _build/)
idx = io.open(R + 'index.html', encoding='utf-8').read()
css = io.open(os.path.join(S, 'pdp_css.css'), encoding='utf-8').read()
body = io.open(os.path.join(S, 'pdp_body.html'), encoding='utf-8').read()
js = io.open(os.path.join(S, 'pdp_js.html'), encoding='utf-8').read()

def cut(a, b, include_b=False):
    i = idx.index(a); j = idx.index(b, i)
    return idx[i:(j + len(b)) if include_b else j]

# <head> through the shared stylesheet (home styles = header, menu, footer, FAQ, tokens)
head = cut('<!doctype html>', '</style>', True)
head = head.replace('<title>Gataca – Live Longer Through Peak Performance</title>',
                    '<title>BioSolve Berberine – Gataca</title>\n<meta name="description" content="BioSolve Berberine: next-gen berberine with 9x better absorption, plus Chromium, ALA, Green Tea Extract and Milk Thistle.">')
vw = cut('<script>\n/* --vw', '</script>', True)
headers = cut('  <!-- ================= HEADER: MOBILE', '  <div class="hero">')
footer = cut('  <!-- ================= FOOTER', '</main>')
drawer = cut('<!-- ================= MENU DRAWER', '</aside>', True)
# header fold + menu drawer scripts (first <script> after the drawer)
after = idx.index('</aside>')
s1 = idx.index('<script>', after); e1 = idx.index('</script>', s1) + len('</script>')
shared_js = idx[s1:e1]
editbar = cut('<!-- Edit mode:', '</body>').replace("a.download='index.html'", "a.download='pdp.html'")

out = (head + '\n<style>' + css + '</style>\n' + vw + '\n</head>\n<body class="page-pdp">\n<main class="wrap" data-editable>\n\n'
       + headers + body + '\n' + footer + '</main>\n\n' + drawer + '\n\n' + shared_js + '\n' + js + '\n' + editbar + '</body>\n</html>\n')
io.open(R + 'pdp.html', 'w', encoding='utf-8', newline='').write(out)
print('pdp.html', len(out))
