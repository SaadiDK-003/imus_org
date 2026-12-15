"""Generate the Shopify import from the editable client catalog and weight variants."""
import csv
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
products = json.loads((root / 'catalog/products.json').read_text())
headers = ['Handle', 'Title', 'Body (HTML)', 'Vendor', 'Type', 'Tags', 'Published', 'Option1 Name', 'Option1 Value', 'Variant SKU', 'Variant Grams', 'Variant Inventory Tracker', 'Variant Inventory Policy', 'Variant Fulfillment Service', 'Variant Price', 'Variant Requires Shipping', 'Image Src', 'Image Position', 'Image Alt Text', 'Status']
rows = []
for product in products:
    if not product['asset']:
        continue
    for index, variant in enumerate(product['variants']):
        row = {'Handle': product['handle'], 'Option1 Name': 'Weight', 'Option1 Value': variant['weight'], 'Variant SKU': variant['sku'], 'Variant Grams': variant['grams'], 'Variant Inventory Tracker': '', 'Variant Inventory Policy': 'deny', 'Variant Fulfillment Service': 'manual', 'Variant Price': f"{variant['price']:.2f}", 'Variant Requires Shipping': 'TRUE'}
        if index == 0:
            row.update({'Title': product['title'], 'Body (HTML)': f"<p>{product['title']} by Imus Organics.</p><p>Available pack size: 100 g.</p>", 'Vendor': 'Imus Organics', 'Type': 'Powder', 'Tags': ', '.join(['Imus Organics', *product['collections']]), 'Published': 'TRUE', 'Status': 'active', 'Image Src': 'https://imusorganics-1jg50cri.myshopify.com/cdn/shop/t/3/assets/' + product['asset'], 'Image Position': 1, 'Image Alt Text': product['title'] + ' — Imus Organics 100 g'})
        rows.append(row)
with (root / 'catalog/shopify-products.csv').open('w', newline='') as file:
    writer = csv.DictWriter(file, fieldnames=headers, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
print(f'Generated {len(rows)} variants for {len(set(row["Handle"] for row in rows))} products.')
