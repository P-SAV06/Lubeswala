from django.core.management.base import BaseCommand
from store.models import Category, Product, Discount, PriceHistory, Review
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
import random

class Command(BaseCommand):
    help = 'Seeds the database with Lubeswala product catalog'

    def handle(self, *args, **kwargs):
        self.stdout.write('Clearing old data...')
        Review.objects.all().delete()
        Product.objects.all().delete()
        Category.objects.all().delete()
        
        # We need a dummy user for reviews
        user, _ = User.objects.get_or_create(username='test_user', email='test@test.com')
        user.set_password('password123')
        user.save()

        categories = [
            {'name': '2-Wheeler Oils', 'slug': '2-wheeler-oils'},
            {'name': '4-Wheeler Oils', 'slug': '4-wheeler-oils'},
            {'name': 'Heavy Vehicle Oils', 'slug': 'heavy-vehicle-oils'},
            {'name': 'Heavy Machinery Oils', 'slug': 'heavy-machinery-oils'},
            {'name': 'Coolants & Top-ups', 'slug': 'coolants-topups'},
        ]

        cat_objs = {}
        for cat_data in categories:
            cat_objs[cat_data['slug']] = Category.objects.create(**cat_data)
        
        self.stdout.write('Created Categories.')

        products_data = [
            # < Rs 100 Tier (Small packs, daily use)
            {"sku": "CAS-2W-100ML", "title": "Castrol Activ 4T Sachet", "brand": "Castrol", "pack_size": "100ml", "category": cat_objs["2-wheeler-oils"], "base_price": 50.00, "oem_approvals": "JASO MA2", "drain_interval": "1000 km"},
            {"sku": "MOB-CHAIN-50ML", "title": "Mobil Chain Lube Spray", "brand": "Mobil", "pack_size": "50ml", "category": cat_objs["2-wheeler-oils"], "base_price": 85.00, "oem_approvals": "N/A", "drain_interval": "N/A"},
            {"sku": "HP-KOOL-250ML", "title": "HP Koolgard Coolant Top-up", "brand": "HP Lubricants", "pack_size": "250ml", "category": cat_objs["coolants-topups"], "base_price": 95.00, "oem_approvals": "Maruti Suzuki, Hyundai", "drain_interval": "N/A"},
            
            # Rs 150 - Rs 2000 Tier (Mid-range)
            {"sku": "CAS-2W-1L", "title": "Castrol Activ 4T 20W-40", "brand": "Castrol", "pack_size": "1L", "category": cat_objs["2-wheeler-oils"], "base_price": 450.00, "oem_approvals": "Honda, Hero, Bajaj", "drain_interval": "3000 km"},
            {"sku": "MOB-2W-1L", "title": "Mobil Super Moto 10W-30", "brand": "Mobil", "pack_size": "1L", "category": cat_objs["2-wheeler-oils"], "base_price": 420.00, "oem_approvals": "Honda, Hero", "drain_interval": "2500 km"},
            {"sku": "CAS-4W-3L", "title": "Castrol MAGNATEC 5W-30", "brand": "Castrol", "pack_size": "3L", "category": cat_objs["4-wheeler-oils"], "base_price": 1850.00, "oem_approvals": "Ford, Maruti Suzuki, Hyundai", "drain_interval": "10,000 km"},
            
            # Rs 2000+ Tier (Premium & Industrial)
            {"sku": "MOB-4W-3.5L", "title": "Mobil 1 FS X2 5W-40 Fully Synthetic", "brand": "Mobil", "pack_size": "3.5L", "category": cat_objs["4-wheeler-oils"], "base_price": 3200.00, "oem_approvals": "Porsche A40, MB-Approval 229.3", "drain_interval": "15,000 km"},
            {"sku": "MAK-HV-15L", "title": "MAK Diamond 15W-40", "brand": "MAK", "pack_size": "15L", "category": cat_objs["heavy-vehicle-oils"], "base_price": 4500.00, "oem_approvals": "Tata Motors, Ashok Leyland", "drain_interval": "36,000 km"},
            {"sku": "SRV-HV-20L", "title": "SERVO Premium CF4 15W-40", "brand": "SERVO", "pack_size": "20L", "category": cat_objs["heavy-vehicle-oils"], "base_price": 6200.00, "oem_approvals": "Volvo VDS, MB 228.1", "drain_interval": "40,000 km"},
            {"sku": "MOB-HM-210L", "title": "Mobil DTE 25 Hydraulic Oil", "brand": "Mobil", "pack_size": "210L", "category": cat_objs["heavy-machinery-oils"], "base_price": 35000.00, "oem_approvals": "Bosch Rexroth, Denison", "drain_interval": "Continuous"},
            {"sku": "CAS-HM-210L", "title": "Castrol Hyspin AWS 68", "brand": "Castrol", "pack_size": "210L", "category": cat_objs["heavy-machinery-oils"], "base_price": 32000.00, "oem_approvals": "Cincinnati Machine", "drain_interval": "Continuous"},
        ]

        self.stdout.write('Seeding Products, Price History, and Reviews...')
        for data in products_data:
            product = Product.objects.create(
                sku=data['sku'],
                title=data['title'],
                brand=data['brand'],
                pack_size=data['pack_size'],
                category=data['category'],
                base_price=data['base_price'],
                description=f"High quality {data['title']} by {data['brand']}. Ideal for industrial and automotive applications.",
                application_guide="Please refer to your vehicle/machinery owner's manual for proper viscosity grade and specifications.",
                drain_interval=data['drain_interval'],
                oem_approvals=data['oem_approvals'],
                specs={"Viscosity": "Check manual", "Type": "Synthetic / Mineral"}
            )
            
            # Assign images
            if "210L" in data['pack_size']:
                product.image.name = "products/drum.png"
            else:
                product.image.name = "products/bottle.png"
            product.save()

            # Create price history
            current_price = float(data['base_price'])
            for i in range(6, 0, -1):
                past_date = timezone.now() - timedelta(days=30*i)
                hist_price = current_price * (1 + random.uniform(-0.05, 0.05))
                PriceHistory.objects.create(
                    product=product,
                    price=hist_price,
                )
                PriceHistory.objects.filter(pk=PriceHistory.objects.last().pk).update(recorded_at=past_date)

            # Random discounts
            if random.random() > 0.6:
                Discount.objects.create(
                    product=product,
                    discount_percentage=random.uniform(5.0, 15.0),
                    start_date=timezone.now() - timedelta(days=2),
                    end_date=timezone.now() + timedelta(days=5)
                )
                
            # Add some reviews
            for _ in range(random.randint(1, 3)):
                Review.objects.create(
                    product=product,
                    user=user,
                    rating=random.randint(4, 5),
                    comment="Excellent quality, exact specification as required. Will buy again in bulk."
                )

        self.stdout.write(self.style.SUCCESS('Successfully seeded database with Lubeswala catalog (multi-tier pricing)!'))
