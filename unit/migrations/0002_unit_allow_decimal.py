from django.db import migrations, models

# Common measurable units that are normally sold in fractions. Everything else
# (Nos, Pcs, Box, ...) stays whole-number only until ticked in Unit master.
DECIMAL_UNIT_NAMES = {
    'kg', 'kgs', 'kilogram', 'kilograms', 'g', 'gm', 'gms', 'gram', 'grams', 'mg',
    'quintal', 'ton', 'tons', 'tonne', 'tonnes', 'mt', 'lb', 'lbs', 'oz',
    'l', 'ltr', 'ltrs', 'lit', 'litre', 'litres', 'liter', 'liters', 'ml',
    'm', 'mtr', 'mtrs', 'meter', 'meters', 'metre', 'metres', 'cm', 'mm', 'km',
    'ft', 'feet', 'foot', 'inch', 'inches', 'yd', 'yard', 'yards',
    'sqft', 'sq.ft', 'sq ft', 'sqm', 'sq.m', 'sq m',
}


def mark_measurable_units(apps, schema_editor):
    Unit = apps.get_model('unit', 'Unit')
    db = schema_editor.connection.alias
    for unit in Unit.objects.using(db).all():
        name = (unit.unit_name or '').strip().lower()
        if name in DECIMAL_UNIT_NAMES:
            unit.allow_decimal = True
            unit.save(update_fields=['allow_decimal'])


class Migration(migrations.Migration):

    dependencies = [
        ('unit', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='unit',
            name='allow_decimal',
            field=models.BooleanField(
                default=False,
                help_text='Tick for measurable units (Kg, Ltr, Mtr...) that can be sold in fractions such as 2.5. Leave unticked for countable units like Nos or Pcs.',
            ),
        ),
        migrations.RunPython(mark_measurable_units, migrations.RunPython.noop),
    ]
