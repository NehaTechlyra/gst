from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('user', '0012_user_assigned_location_id'),
    ]

    operations = [
        migrations.AddField(
            model_name='user',
            name='can_access_all_locations',
            field=models.BooleanField(
                default=False,
                help_text='Allow this user to view and manage records across every company location.',
                verbose_name='Access all locations',
            ),
        ),
    ]
