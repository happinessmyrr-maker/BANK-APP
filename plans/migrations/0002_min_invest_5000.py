from decimal import Decimal
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('plans', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='savingsplan',
            name='min_amount',
            field=models.DecimalField(decimal_places=2, default=Decimal('5000.00'), max_digits=14),
        ),
    ]
