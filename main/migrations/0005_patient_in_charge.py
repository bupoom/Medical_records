from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):

    dependencies = [
        ('main', '0004_alter_patient_allergies'),
    ]

    operations = [
        migrations.AddField(
            model_name='patient',
            name='in_charge',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='patients', to='main.user'),
        ),
    ]
