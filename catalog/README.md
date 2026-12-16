# Imus Organics catalog and delivery

## Prices

On December 16, 2026, the merchant requested a one-time PKR 100 increase to each product's original price. All 21 active products were updated and verified in Shopify. The 32 source products, including those awaiting images, use the same increase.

Each variant in `products.json` retains `base_price` for reference. `price` is the final selling price, including the PKR 100 increase. The import generator uses `price` directly and does not add another increase when rerun.

Run `python3 scripts/build-product-import.py` from the project root to rebuild `shopify-products.csv`. Products without an image are omitted. This is the full initial catalog import, not a price-only update file. Manage later prices and inventory in Shopify admin, and keep the source catalog in sync before another import.

## Delivery

Delivery charges are native Shopify settings, separate from product prices and the theme:

- Karachi local delivery: PKR 250 per order, with no minimum order amount.
- Standard delivery across Pakistan: PKR 350 per order.
- The previous PKR 4,619 rate and its Urdu label were replaced with PKR 350 and `Standard delivery`.

The store uses market-driven shipping. Edit the active standard rate in the [Pakistan market](https://admin.shopify.com/store/imusorganics-1jg50cri/markets/66143813874#shipping). The legacy General shipping profile also contains the corrected PKR 350 rate so it remains correct if the store switches back to profiles.

Manage Karachi in [local delivery settings](https://admin.shopify.com/store/imusorganics-1jg50cri/settings/shipping/local_delivery/97322762482). Its postal-code rules are `74*`, `75*`, `074*`, `075*`, with `74000` also explicitly listed. These cover the Karachi postcode ranges in the [Pakistan Post directory](https://www.pakpost.gov.pk/postcodes.php). The customer-facing method is Shopify's `Local Delivery`; eligible Karachi addresses receive the PKR 250 option alongside standard delivery. Enter the correct postcode at checkout.

## Verified checkout examples

For one 100 g Neem Powder at PKR 400:

| Destination | Delivery | Total |
| --- | ---: | ---: |
| Karachi, 74000, local delivery | PKR 250 | PKR 650 |
| Lahore, 54000 | PKR 350 | PKR 750 |
| Hyderabad, 71000 | PKR 350 | PKR 750 |

These were checkout rate checks only. No order was placed, and the test cart was cleared.
