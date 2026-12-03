# Notes for the Shopify port

## Home product cards: title

`snippets/card-title.liquid` splits `product.title` into name / size / tagline for display, the same way as
`_build/titles.py`. Product titles in Shopify are not changed.

## Home product row: goal filter pills

Each pill is a gataca.in goal collection; a card shows under a pill when the product is in that collection.
On Shopify, take the card's list straight from the product's collections (no tags to maintain):

    <article class="product" data-goals="{{ product.collections | map: 'handle' | join: ' ' }}">

and give each pill block a collection picker; the pill's key is `{{ block.settings.collection.handle }}`.

| Pill | Collection handle | Products in it (3 Dec 2026) |
|---|---|---|
| Healthy Aging | longevity | TMG, Liposomal Trans-Resveratrol, Pure Trans-Resveratrol, Creatine Monohydrate, Liposomal Vitamin C |
| Metabolism & Weight | metabolism | Liposomal Trans-Resveratrol, Pure Trans-Resveratrol, Creatine Monohydrate, Liposomal Vitamin C |
| Energy & Focus | congnition | TMG, Creatine Monohydrate, Liposomal Vitamin C |
| Sleep & Recovery | sleep (not on the store yet) | Magnesium Bisglycinate, the product the menu's Sleep goal opens |
| Strength & Performance | athletic-performance | TMG, Liposomal Trans-Resveratrol, Pure Trans-Resveratrol, Creatine Monohydrate, Liposomal Vitamin C |
| Heart Health | trans-resveratrol (the menu's Heart Health link) | Liposomal Trans-Resveratrol, Pure Trans-Resveratrol |

BioSolve Berberine, Super Loop, Iron Bisglycinate, Clear Creatine + Taurine and Dear Delhi are in none of these
collections on the store, so they only show under "All". Adding them to a collection in Shopify admin makes them show
under that pill, with no theme change.

## Home product cards: 30 / 60 capsule switch

Shown only when the product has a "Size" option (today: BioSolve Berberine, Liposomal Vitamin C, both
Trans-Resveratrols). Each button carries the lowest price for that size; tapping it updates "Starting at" and adds
`&size=30|60` to the card link, which the product page uses to preselect the size. In the theme:

    {%- assign size_opt = product.options_with_values | where: 'name', 'Size' | first -%}
    {%- if size_opt -%}
      <div class="sizes" role="group" aria-label="Bottle size">
      {%- for v in size_opt.values -%}
        {%- assign low = nil -%}
        {%- for var in product.variants -%}{%- if var.options contains v -%}{%- if low == nil or var.price < low -%}{%- assign low = var.price -%}{%- endif -%}{%- endif -%}{%- endfor -%}
        <button type="button" aria-pressed="{% if forloop.first %}true{% else %}false{% endif %}" data-size="{{ v | split: ' ' | first }}" data-price="{{ low | divided_by: 100 }}">{{ v | replace: 'capsules', 'caps' }}</button>
      {%- endfor -%}
      </div>
    {%- else -%}<div class="sizes" aria-hidden="true"></div>{%- endif -%}

On a real Shopify product page, link with `?variant=<id>` instead of `&size=`.
