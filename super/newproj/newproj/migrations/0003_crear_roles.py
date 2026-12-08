"""Crea los tres roles (grupos) y deja como Administrador a quienes ya tenían acceso al panel."""
from django.db import migrations

ROLES = ['Administrador', 'Empleado', 'Cliente']


def crear_roles(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    User = apps.get_model('auth', 'User')
    grupos = {nombre: Group.objects.get_or_create(name=nombre)[0] for nombre in ROLES}
    for usuario in User.objects.filter(is_staff=True) | User.objects.filter(is_superuser=True):
        usuario.groups.add(grupos['Administrador'])


def quitar_roles(apps, schema_editor):
    apps.get_model('auth', 'Group').objects.filter(name__in=ROLES).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('newproj', '0002_roles_categorias_pedidos'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.RunPython(crear_roles, quitar_roles),
    ]
