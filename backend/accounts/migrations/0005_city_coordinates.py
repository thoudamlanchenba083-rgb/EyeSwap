from django.db import migrations

COORDS = {
    'Chennai': (13.08, 80.27), 'Coimbatore': (11.02, 76.96), 'Madurai': (9.93, 78.12),
    'Tiruchirappalli': (10.79, 78.70), 'Salem': (11.66, 78.15), 'Tirunelveli': (8.71, 77.76),
    'Vellore': (12.92, 79.13), 'Erode': (11.34, 77.72), 'Bengaluru': (12.97, 77.59),
    'Mysuru': (12.30, 76.64), 'Kochi': (9.93, 76.27), 'Thiruvananthapuram': (8.52, 76.94),
    'Hyderabad': (17.39, 78.49), 'Mumbai': (19.08, 72.88), 'Pune': (18.52, 73.86),
    'Delhi': (28.61, 77.21), 'Kolkata': (22.57, 88.36), 'Ahmedabad': (23.02, 72.57),
    'Puducherry': (11.94, 79.81),
}


def fill(apps, schema_editor):
    City = apps.get_model('accounts', 'City')
    for name, (lat, lng) in COORDS.items():
        City.objects.filter(name=name).update(lat=lat, lng=lng)


class Migration(migrations.Migration):
    dependencies = [('accounts', '0004_city_lat_city_lng')]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
