from django.contrib.auth.hashers import make_password
from django.db import migrations


def hash_existing_passwords(apps, schema_editor):
    users = apps.get_model("magazin_audi", "Utilizator").objects.using(schema_editor.connection.alias)
    for user in users.all().iterator():
        user.parola = make_password(user.parola)
        user.save(update_fields=["parola"])


class Migration(migrations.Migration):
    dependencies = [("magazin_audi", "0007_utilizator")]
    operations = [migrations.RunPython(hash_existing_passwords)]
