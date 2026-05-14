from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='User',
            fields=[
                ('id', models.BigAutoField(auto_created=True,
                 primary_key=True, serialize=False, verbose_name='ID')),
                ('password', models.CharField(
                    max_length=128, verbose_name='password')),
                ('last_login', models.DateTimeField(
                    blank=True, null=True, verbose_name='last login')),
                ('is_superuser', models.BooleanField(default=False)),
                ('email', models.EmailField(max_length=254,
                 unique=True, verbose_name='Email')),
                ('name', models.CharField(max_length=124, verbose_name='Имя')),
                (
                    'surname',
                    models.CharField(
                        max_length=124,
                        verbose_name='Фамилия'
                    )
                ),
                ('avatar', models.ImageField(blank=True,
                 upload_to='avatars/', verbose_name='Аватар')),
                ('phone', models.CharField(blank=True,
                 max_length=12, verbose_name='Телефон')),
                (
                    'github_url',
                    models.URLField(
                        blank=True,
                        verbose_name='GitHub'
                    )
                ),
                ('about', models.TextField(blank=True,
                 max_length=256, verbose_name='О себе')),
                ('is_active', models.BooleanField(default=True)),
                ('is_staff', models.BooleanField(default=False)),
            ],
            options={
                'verbose_name': 'Пользователь',
                'verbose_name_plural': 'Пользователи',
                'ordering': ['id'],
            },
        ),
    ]
