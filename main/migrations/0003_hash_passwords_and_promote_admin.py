from django.contrib.auth.hashers import make_password
from django.db import migrations


def hash_existing_passwords(apps, schema_editor):
    User = apps.get_model('main', 'User')
    for user in User.objects.all():
        # Passwords created before password hashing was introduced are stored
        # in plain text. Django's hashed format always contains '$'
        # (algorithm$salt$hash), so anything without one is legacy plain text.
        if '$' not in user.password:
            user.password = make_password(user.password)
            user.save(update_fields=['password'])

    admin_user = User.objects.filter(username='bupoom').first()
    if admin_user and admin_user.role != 'admin':
        admin_user.role = 'admin'
        admin_user.save(update_fields=['role'])


def reverse_noop(apps, schema_editor):
    # Hashing is not reversible and demoting the admin back isn't meaningful.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0002_alter_medicalrecord_options_alter_patient_options_and_more'),
    ]

    operations = [
        migrations.RunPython(hash_existing_passwords, reverse_noop),
    ]
