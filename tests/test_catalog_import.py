"""Regression checks for mixed units, future sizes, and safe catalog exports."""
import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    'product_import', Path(__file__).resolve().parents[1] / 'scripts/build-product-import.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CatalogImportTest(unittest.TestCase):
    def setUp(self):
        self.product = {
            'title': 'Hair Oil', 'handle': 'hair-oil', 'collections': ['Hair Oil'],
            'product_type': 'Hair Oil', 'option_name': 'Size',
            'image_url': 'https://cdn.shopify.com/test/oil.webp',
            'variants': [
                {'size': '180 ml', 'price': 999, 'sku': 'OIL-180', 'shipping_grams': None},
                {'size': '250 ml', 'price': 1499, 'sku': 'OIL-250', 'shipping_grams': 320},
            ],
        }

    def test_future_sizes_keep_prices_units_and_actual_mass(self):
        first, second = module.product_rows([self.product])
        self.assertEqual(first['Option1 Name'], 'Size')
        self.assertEqual(first['Option1 Value'], '180 ml')
        self.assertEqual(first['Variant Price'], '999.00')
        self.assertEqual(first['Variant Grams'], '')
        self.assertEqual(second['Option1 Value'], '250 ml')
        self.assertEqual(second['Variant Price'], '1499.00')
        self.assertEqual(second['Variant Grams'], 320)
        self.assertIn('180 ml, 250 ml', first['Body (HTML)'])
        self.assertNotIn('Variant Inventory Tracker', module.HEADERS)
        self.assertNotIn('Variant Inventory Qty', module.HEADERS)

    def test_targeted_export_does_not_include_other_products(self):
        self.assertEqual(module.product_rows([self.product], {'face-wash'}), [])

    def test_secondary_media_does_not_duplicate_variant(self):
        self.product['media'] = [
            {'url': self.product['image_url']},
            {'url': 'https://cdn.shopify.com/test/usage.webp', 'alt': 'How to use'},
        ]
        rows = module.product_rows([self.product])
        self.assertEqual(len(rows), 3)
        self.assertNotIn('Variant Price', rows[-1])
        self.assertEqual(rows[-1]['Image Position'], 2)

    def test_legacy_gram_packs_keep_their_option(self):
        self.product.pop('option_name')
        self.product['variants'] = [{'weight': '100 g', 'grams': 100, 'price': 400, 'sku': 'NEEM-100'}]
        row = module.product_rows([self.product])[0]
        self.assertEqual(row['Option1 Name'], 'Weight')
        self.assertEqual(row['Variant Grams'], 100)


if __name__ == '__main__':
    unittest.main()
