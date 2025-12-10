"""
Django management command для сброса пароля пользователя
Использование: python manage.py reset_password --username admin --password newpassword
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Сбрасывает пароль пользователя'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            required=True,
            help='Имя пользователя'
        )
        parser.add_argument(
            '--password',
            type=str,
            required=True,
            help='Новый пароль'
        )

    def handle(self, *args, **options):
        username = options['username']
        password = options['password']

        try:
            user = User.objects.get(username=username)
            user.set_password(password)
            user.save()
            self.stdout.write(
                self.style.SUCCESS(f'Пароль для пользователя "{username}" успешно изменен!')
            )
        except User.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'Пользователь "{username}" не найден!')
            )

