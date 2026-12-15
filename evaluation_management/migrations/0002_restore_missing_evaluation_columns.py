from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('evaluation_management', '0001_initial'),
    ]

    operations = [

        migrations.RunSQL(

            sql=[
                """
                ALTER TABLE evaluation_management_evaluation
                ADD COLUMN evaluation_type varchar(10)
                NOT NULL DEFAULT 'tutor';
                """,

                """
                ALTER TABLE evaluation_management_evaluation
                ADD COLUMN reasoning TEXT NULL;
                """,

                """
                ALTER TABLE evaluation_management_evaluation
                ADD COLUMN model_name varchar(100) NULL;
                """
            ],

            reverse_sql=[
                """
                ALTER TABLE evaluation_management_evaluation
                DROP COLUMN model_name;
                """,

                """
                ALTER TABLE evaluation_management_evaluation
                DROP COLUMN reasoning;
                """,

                """
                ALTER TABLE evaluation_management_evaluation
                DROP COLUMN evaluation_type;
                """
            ]

        )

    ]