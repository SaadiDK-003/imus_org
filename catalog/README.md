# Imus Organics catalog and delivery

## Prices

On December 16, 2026, the merchant requested a one-time PKR 100 increase to each product's original price. All 21 active products were updated and verified in Shopify. The 32 source products, including those awaiting images, use the same increase.

The original herb variants retain `base_price` for reference. Their `price` includes that one-time PKR 100 increase. New products use the merchant's explicitly confirmed final prices below; no further PKR 100 is added. The import generator always uses `price` directly.

Run `python3 scripts/build-product-import.py` from the project root to rebuild `shopify-products.csv`. Products without an uploaded image URL are omitted. This is a full catalog import, not a price-only update file. Manage later prices and inventory in Shopify admin, and keep the source catalog in sync before another import.

## New ranges and future sizes

| Product | Launch size | Final price | Included |
| --- | --- | ---: | --- |
| Hair Oil | 180 ml | PKR 999 | Bottle and box as pictured |
| Pearl White Powder Face Wash | 60 g | PKR 750 | Face wash bottle |
| Herbal Skin Brightening Powder | 125 g | PKR 1,299 | Pouch and one free applicator brush |

All use standard delivery charges. The client confirmed 125 g for the powder, even though one promotional poster appears to show 120 g. Do not use the old free-delivery or PKR 200 delivery artwork.

Each formula is one Shopify product with a native `Size` option. Add future g/ml values to that product in Shopify admin, then set each variant's price, SKU, media, and inventory. Assign `product.skin-care` to skin care products and `product.hair-oil` to oils. Their category templates provide relevant FAQs and recommendations without the generic 100 g powder text. The selected variant controls cart contents and pricing.

The three new products start with inventory tracking off because no real stock counts were supplied. They show `Available to order`, without a fabricated stock quantity or progress bar. Enable Track quantity and enter actual stock in Shopify admin when known. Existing herb inventory settings were preserved.

Keep `net_quantity` and `unit` separate from `shipping_grams`; 180 ml does not imply a shipping weight of 180 g. Shipping mass for the new products is unconfirmed and is not invented by the importer. Enter the actual packed mass before enabling any weight-based shipping rates.

The importer accepts `--handles` and `--output` for targeted additions. `catalog/new-care-products.csv` contains only the three new products. The exported CSV omits inventory tracker and quantity columns, preserves each product's option name, supports additional sizes, and uses uploaded Shopify media URLs instead of a hardcoded theme asset path. Avoid importing the full CSV over admin-managed products without syncing their current data first.

## Theme editor organization

- The homepage product tabs and story image are combined into one interactive category section, avoiding a second repeated product grid.
- Product templates → Product information → Category appearance: choose Brand green or Skin care accent and edit accent/background colors.
- Collection templates → Collection products → Category appearance: equivalent controls for the collection page.
- Related products → Product selection: same-collection recommendations by default; the section hides when no other product exists.
- Product FAQ blocks remain editable in the corresponding category template.
- Homepage → Shop everyday rituals: heading and introduction, shoppable scene and image description, then category hotspot blocks. Each block groups the collection, category introduction, optional featured products, Explore collection button, and circle position. Leave featured products blank to show up to two products from that collection automatically; Hair Oil currently has one. The same composition is retained across screens; the selected category appears beside the image on desktop and below on smaller screens.

Original header, banners, fonts, buttons, and footer design are retained. The two new skin care product images use pink backgrounds. See `image-sources/README.md` for source photos and editing prompts.

Product card photographs fill their image frames with `object-fit: cover`, removing the empty strips created by fitting portrait oil media inside square product cards. The shoppable section reuses native product cards and live Shopify prices, sizes, availability, quick view, and wishlist controls.

## Validation

Theme checks and Shopify Liquid/schema validation pass. The importer regression suite covers future sizes, exact final prices, separate volume/mass, targeted exports, legacy gram packs, and secondary media. Local browser checks cover responsive layouts, product pages, quick view, and adding/removing the 60 g face wash from the cart. The combined category section was verified at 320, 390, 768, 1024, and 1440 px: no horizontal overflow, one active category panel, correct product selections, Explore collection links, full-frame card images, keyboard Enter/Space, and the 60 g / PKR 750 face wash quick view.

An isolated draft product verified two sizes: price, SKU, hidden variant ID, image, and variant URL changed together and returned correctly to the first size. That development product was archived after the check. No test order was placed.

## Delivery

Delivery charges are native Shopify settings, separate from product prices and the theme:

- Karachi delivery: PKR 250 per order, with no minimum order amount.
- Standard delivery across Pakistan: PKR 350 per order.
- The previous PKR 4,619 rate and its Urdu label were replaced with PKR 350 and `Standard delivery`.

The store uses market-driven shipping. Edit the active standard rate in the [Pakistan market](https://admin.shopify.com/store/imusorganics-1jg50cri/markets/66143813874#shipping). The legacy General shipping profile also contains the corrected PKR 350 rate so it remains correct if the store switches back to profiles.

Both ordinary shipping rates are active in the Pakistan market and apply to all products from Shop location. Keep that origin location assigned to each rate group when editing rates; a group with no origin does not appear at checkout.

[SO: Shipping Rules](https://admin.shopify.com/store/imusorganics-1jg50cri/apps/so-shipping-rules/app/rules) has one active rule, `Pakistan shipping: Karachi 250, other cities 350` (ID `d793c8e4-9122-4dfa-b021-8892205f6b4d`). Shipping city `is one of` Karachi shows only `Karachi delivery`; otherwise it shows only `Standard delivery`. The action matches delivery method titles, so update the rule if either native rate is renamed. No paid subscription was accepted.

Native [Local Delivery](https://admin.shopify.com/store/imusorganics-1jg50cri/settings/shipping/local_delivery/97322762482) is disabled. Customers now receive one ordinary shipping method automatically, without choosing Local Delivery or entering its second mobile number. The usual address phone field remains optional. Karachi eligibility uses the city rather than the postcode.

## Verified checkout examples

For one 100 g Neem Powder at PKR 400:

| Destination | Delivery | Total |
| --- | ---: | ---: |
| Karachi, 74000, only Karachi delivery | PKR 250 | PKR 650 |
| karachi, no postcode, only Karachi delivery | PKR 250 | PKR 650 |
| Lahore, 54000 | PKR 350 | PKR 750 |
| Hyderabad, 71000 | PKR 350 | PKR 750 |

Each destination returned exactly one shipping option. The checkout UI confirmed only the ordinary optional address phone field. These were checkout rate checks only. No order was placed, and the test address and cart were cleared. See `previews/karachi-shipping-checkout.jpg` for the lowercase-city/no-postcode check.
