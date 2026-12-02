from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Seeds comprehensive, realistic, and professionally structured demo business data for TechBazaar in PostgreSQL."

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear-seed',
            action='store_true',
            help='Clear previously seeded orders, payments, shipments, reviews, and customers before reseeding.'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("Executing TechBazaar E-Commerce Demo Data Seed..."))
        call_command('seed_ecommerce_data', *args, **options)
        self.stdout.write(self.style.SUCCESS("Demo seeding completed successfully!"))
