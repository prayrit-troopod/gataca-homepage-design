"""How the HOME PAGE product cards show a title. Mirrors _build/shopify/snippets/card-title.liquid.
Display only: the Shopify product title is never changed, and the product page shows it in full.

  "Liposomal Trans-Resveratrol (50%) - 500 mg | More Repair, Better Heart, More Life"
   -> name "Liposomal Trans-Resveratrol", tagline "More Repair, Better Heart, More Life"
   (spec "50% · 500 mg" is worked out too but not shown on the cards)

name    = text before the first "|", without anything after " - " or inside "( )"
spec    = what was in "( )" and after " - ", joined with " · "
tagline = the first "|" part after the name, up to its first "."
rest    = every "|" part after the name (the product page shows it in full)
"""


def split_title(title):
    parts = [p.strip() for p in title.split('|') if p.strip()]
    name, spec = parts[0], []
    if ' - ' in name:
        name, after = name.split(' - ', 1)
        spec.append(after.strip())
    if '(' in name:
        before, inside = name.split('(', 1)
        spec.insert(0, inside.split(')')[0].strip())
        name = before
    tagline = parts[1].split('.')[0].strip() if len(parts) > 1 else ''
    return {'name': name.strip(), 'spec': ' · '.join(spec), 'tagline': tagline, 'rest': ' | '.join(parts[1:])}
