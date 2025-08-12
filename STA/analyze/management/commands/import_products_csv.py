import pandas as pd
from django.core.management.base import BaseCommand
from analyze.models import Product

class Command(BaseCommand):
    help = 'Import products from CSV file into Product model'

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str, help='Path to the CSV file')

    def handle(self, *args, **kwargs):
        file_path = kwargs['file_path']
        df = pd.read_csv(file_path)
        df.columns = [col.strip().lower() for col in df.columns]

        products_to_create = []
        for _, row in df.iterrows():
            platform = str(row['platform']).strip().lower()
            if platform not in ['amazon', 'flipkart']:
                continue
            products_to_create.append(Product(
                name=row['product_name'],
                price=row['price'],
                rating=row['rating'],
                platform=platform,
            ))

        Product.objects.bulk_create(products_to_create)
        self.stdout.write(self.style.SUCCESS(f"Successfully imported {len(products_to_create)} products"))
