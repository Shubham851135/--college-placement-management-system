
from django.db import migrations


def recreate_missing_tables(apps, schema_editor):
    RoundResult = apps.get_model('placements', 'RoundResult')
    SelectionRecord = apps.get_model('placements', 'SelectionRecord')

    existing_tables = set(
        schema_editor.connection.introspection.table_names()
    )

    models_to_check = [RoundResult, SelectionRecord]

    for model in models_to_check:
        table_name = model._meta.db_table

        if table_name not in existing_tables:
            schema_editor.create_model(model)
            existing_tables.add(table_name)


class Migration(migrations.Migration):

    atomic = False

    dependencies = [
        ('placements', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(
            recreate_missing_tables,
            reverse_code=migrations.RunPython.noop,
        ),
    ]
