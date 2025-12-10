"""
Django management command для создания пользователя
Использование: python manage.py create_user
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.authentication.models import Role

User = get_user_model()


class Command(BaseCommand):
    help = 'Создает пользователя в системе'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            default='admin',
            help='Имя пользователя (по умолчанию: admin)'
        )
        parser.add_argument(
            '--email',
            type=str,
            default='admin@example.com',
            help='Email пользователя (по умолчанию: admin@example.com)'
        )
        parser.add_argument(
            '--password',
            type=str,
            default='admin123',
            help='Пароль пользователя (по умолчанию: admin123)'
        )
        parser.add_argument(
            '--first-name',
            type=str,
            default='Администратор',
            help='Имя пользователя'
        )
        parser.add_argument(
            '--last-name',
            type=str,
            default='Системы',
            help='Фамилия пользователя'
        )
        parser.add_argument(
            '--phone',
            type=str,
            default='',
            help='Телефон пользователя'
        )
        parser.add_argument(
            '--role',
            type=str,
            choices=[
                'production_director', 'factory_hr', 'outsourcing_director',
                'outsourcing_manager', 'outsourcing_hr', 'temp_employee',
                'commandant', 'factory_master', 'outsourcing_master'
            ],
            help='Роль пользователя'
        )
        parser.add_argument(
            '--superuser',
            action='store_true',
            help='Создать суперпользователя (администратора)'
        )

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        password = options['password']
        first_name = options['first_name']
        last_name = options['last_name']
        phone = options['phone'] or None
        role_name = options.get('role')
        is_superuser = options.get('superuser', False)

        # Проверяем, существует ли пользователь
        if User.objects.filter(username=username).exists():
            self.stdout.write(
                self.style.WARNING(f'Пользователь "{username}" уже существует!')
            )
            return

        # Создаем пользователя
        user_data = {
            'username': username,
            'email': email,
            'first_name': first_name,
            'last_name': last_name,
            'is_staff': is_superuser,
            'is_superuser': is_superuser,
        }
        
        if phone:
            user_data['phone'] = phone

        user = User.objects.create_user(password=password, **user_data)

        # Назначаем роль, если указана
        if role_name:
            try:
                role = Role.objects.get(name=role_name)
                user.role = role
                user.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Роль "{role.get_name_display()}" назначена пользователю')
                )
            except Role.DoesNotExist:
                self.stdout.write(
                    self.style.WARNING(f'Роль "{role_name}" не найдена. Создаю роль...')
                )
                role = Role.objects.create(name=role_name)
                user.role = role
                user.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Роль "{role.get_name_display()}" создана и назначена')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'Пользователь "{username}" успешно создан!\n'
                f'  Email: {email}\n'
                f'  Имя: {first_name} {last_name}\n'
                f'  Суперпользователь: {"Да" if is_superuser else "Нет"}'
            )
        )

