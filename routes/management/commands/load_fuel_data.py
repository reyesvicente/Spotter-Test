import csv
from django.core.management.base import BaseCommand
from routes.models import FuelStation

class Command(BaseCommand):
    help = 'Load fuel stations from updated CSV with new headers'

    def handle(self, *args, **options):
        # Headers: OPIS Truckstop ID,Truckstop Name,Address,City,State,Rack ID,Retail Price
        with open('fuel_prices.csv', mode='r', encoding='utf-8') as file:
            # Use skipinitialspace to handle the space after comma in some rows
            reader = csv.DictReader(file, skipinitialspace=True)
            stations_to_create = []
            for row in reader:
                try:
                    price = float(row['Retail Price'])
                except (ValueError, TypeError):
                    price = 0.0

                stations_to_create.append(FuelStation(
                    truck_stop_id=int(row['OPIS Truckstop ID']),
                    name=row['Truckstop Name'],
                    address=row['Address'],
                    city=row['City'].strip(),
                    state=row['State'].strip(),
                    price=price,
                    latitude=None, # Coordinates missing in new dataset
                    longitude=None
                ))

            # Bulk update or create
            FuelStation.objects.all().delete()
            FuelStation.objects.bulk_create(stations_to_create, ignore_conflicts=True)

        self.stdout.write(self.style.SUCCESS(f'Successfully loaded {len(stations_to_create)} fuel stations'))
