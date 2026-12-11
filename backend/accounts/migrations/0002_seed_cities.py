from django.db import migrations

CITIES = {
    'Tamil Nadu': ['Chennai', 'Coimbatore', 'Madurai', 'Tiruchirappalli', 'Salem', 'Tirunelveli', 'Vellore', 'Erode'],
    'Karnataka': ['Bengaluru', 'Mysuru'], 'Kerala': ['Kochi', 'Thiruvananthapuram'],
    'Telangana': ['Hyderabad'], 'Maharashtra': ['Mumbai', 'Pune'], 'Delhi': ['Delhi'],
    'West Bengal': ['Kolkata'], 'Gujarat': ['Ahmedabad'], 'Puducherry': ['Puducherry'],
}


def seed(apps, schema_editor):
    City = apps.get_model('accounts', 'City')
    for state, names in CITIES.items():
        for name in names:
            City.objects.get_or_create(name=name, state=state)


class Migration(migrations.Migration):
    dependencies = [('accounts', '0001_initial')]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
