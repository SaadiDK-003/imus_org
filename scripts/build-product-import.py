"""Build a product CSV without changing inventory or inventing shipping weights.

Use --handles for later additions. Shopify admin owns live prices and inventory;
sync source records before importing updates to existing products.
"""
import argparse
import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADERS = [
    'Handle', 'Title', 'Body (HTML)', 'Vendor', 'Type', 'Tags', 'Published',
    'Option1 Name', 'Option1 Value', 'Variant SKU', 'Variant Grams',
    'Variant Fulfillment Service', 'Variant Price', 'Variant Requires Shipping',
    'Image Src', 'Image Position', 'Image Alt Text', 'Status',
]


def product_rows(products, handles=None):
    """Return rows for records with uploaded media; size and mass are separate."""
    rows = []
    for product in products:
        if handles is not None and product['handle'] not in handles:
            continue
        media = product.get('media', [])
        image_url = product.get('image_url') or (media[0].get('url') if media else None)
        if not image_url:
            continue
        if not image_url.startswith('https://'):
            raise ValueError(f"{product['handle']}: image_url must be an uploaded HTTPS URL")
        variants = product['variants']
        sizes = [v.get('size', v.get('weight')) for v in variants]
        if not all(sizes):
            raise ValueError(f"{product['handle']}: every variant needs a size")
        description = product.get('description_html') or (
            f"<p>{html.escape(product['title'])} by Imus Organics.</p>"
            f"<p>Available pack sizes: {html.escape(', '.join(sizes))}.</p>"
        )
        for index, variant in enumerate(variants):
            grams = variant.get('shipping_grams', variant.get('grams'))
            row = {
                'Handle': product['handle'],
                'Option1 Name': product.get('option_name', 'Weight'),
                'Option1 Value': sizes[index], 'Variant SKU': variant['sku'],
                'Variant Grams': grams if grams is not None else '',
                'Variant Fulfillment Service': 'manual',
                'Variant Price': f"{variant['price']:.2f}",
                'Variant Requires Shipping': 'TRUE',
            }
            if index == 0:
                row.update({
                    'Title': product['title'], 'Body (HTML)': description,
                    'Vendor': 'Imus Organics',
                    'Type': product.get('product_type', 'Powder'),
                    'Tags': ', '.join(['Imus Organics', *product['collections']]),
                    'Published': 'TRUE', 'Status': 'active',
                    'Image Src': image_url, 'Image Position': 1,
                    'Image Alt Text': f"{product['title']} — Imus Organics",
                })
            rows.append(row)
        for index, image in enumerate(media[1:], start=2):
            rows.append({'Handle': product['handle'], 'Image Src': image['url'],
                         'Image Position': index,
                         'Image Alt Text': image.get('alt', product['title'])})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--handles', help='Comma-separated handles to export; omit for full catalog')
    parser.add_argument('--output', type=Path, default=ROOT / 'catalog/shopify-products.csv')
    args = parser.parse_args()
    products = json.loads((ROOT / 'catalog/products.json').read_text())
    handles = set(args.handles.split(',')) if args.handles else None
    if handles:
        unknown = handles - {p['handle'] for p in products}
        if unknown:
            parser.error('Unknown handles: ' + ', '.join(sorted(unknown)))
    rows = product_rows(products, handles)
    with args.output.open('w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=HEADERS, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(f"Generated {sum('Variant Price' in row for row in rows)} variants for "
          f"{len({row['Handle'] for row in rows})} products.")


if __name__ == '__main__':
    main()
