# pdp.html build

`pdp.html` is generated. The header, menu, footer and FAQ styles are copied from `../index.html`, then the
product page parts below are added. Edit the parts here, not `pdp.html`.

| File | What it is |
|---|---|
| `pdp_body.html` | Product page markup. BioSolve Berberine is the hand-designed default. |
| `pdp_css.css` | Product page styles. |
| `pdp_js.html` | Product page script. Renders any product from `../products-data.js` via `pdp.html?p=<handle>`. |
| `build_pdp.py` | Rebuilds `pdp.html`. Run after changing these parts or the header/menu/footer in `index.html`. |
| `scrape_products.py` | Refreshes `../products-data.js` from the public gataca.in product pages. Needs `beautifulsoup4`. |

Rebuild the page:

    python _build/build_pdp.py

Refresh product data (delete `_build/.cache` first to fetch fresh pages):

    python _build/scrape_products.py
