# Система управления временным персоналом для птицефабрики «Рефтинская»

Многофункциональная система управления временным персоналом с интеграцией в Telegram.

## Технологический стек

- **Backend**: Django 4.x, Django REST Framework
- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS
- **База данных**: PostgreSQL 14+
- **Кеширование и очереди**: Redis, Celery
- **Telegram бот**: Telegraf.js

## Структура проекта

```
reft/
├── backend/              # Django приложение
│   ├── apps/            # Модули системы
│   │   ├── authentication/    # Аутентификация и роли
│   │   ├── factory_plan/      # Модуль "Фабрика План"
│   │   ├── hr_plan/           # Модуль "HR План"
│   │   ├── outsourcing_plan/  # Модуль "Аутсорсинг План"
│   │   ├── employees/          # Модуль "База персонала"
│   │   ├── accommodation/     # Модуль "Проживание"
│   │   ├── factory_fact/       # Модуль "Фабрика Факт"
│   │   ├── outsourcing_fact/   # Модуль "Аутсорсинг Факт"
│   │   ├── notifications/      # Модуль уведомлений
│   │   └── telegram_bot/       # Telegram интеграция
│   └── config/          # Настройки Django
├── frontend/            # React приложение
├── telegram-bot/        # Telegram бот (Telegraf.js)
├── requirements.txt     # Python зависимости
├── docker-compose.yml   # Docker конфигурация
└── README.md
```

## Установка и запуск

### Предварительные требования

- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Redis

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd reft
```

### 2. Настройка Backend

```bash
# Создание виртуального окружения
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Установка зависимостей
pip install -r requirements.txt

# Копирование .env файла
cp .env.example .env
# Отредактируйте .env файл с вашими настройками

# Применение миграций
cd backend
python manage.py makemigrations
python manage.py migrate

# Создание суперпользователя
python manage.py createsuperuser

# Запуск сервера разработки
python manage.py runserver
```

### 3. Настройка Frontend

```bash
cd frontend
npm install
npm run dev
```

### 4. Настройка Telegram бота

```bash
cd telegram-bot
npm install
# Добавьте TELEGRAM_BOT_TOKEN в .env файл
npm run dev
```

### 5. Запуск с Docker

```bash
# Запуск PostgreSQL и Redis
docker-compose up -d

# Далее следуйте инструкциям выше для настройки backend и frontend
```

## Модули системы

1. **Модуль аутентификации** - управление пользователями и ролями
2. **Модуль "Фабрика План"** - создание планов потребности в персонале
3. **Модуль "HR План"** - распределение персонала на штатный и аутсорсинговый
4. **Модуль "Аутсорсинг План"** - распределение временного персонала по операциям
5. **Модуль "База персонала"** - управление профилями временных сотрудников
6. **Модуль "Проживание"** - управление проживанием временного персонала
7. **Модуль "Фабрика Факт"** - фиксация фактической работы персонала (мастера Фабрики)
8. **Модуль "Аутсорсинг Факт"** - фиксация фактической работы персонала (мастера Аутсорсера)
9. **Модуль уведомлений** - система уведомлений между участниками
10. **Telegram-интеграция** - мини-приложение для оперативных действий

## Роли пользователей

- Директор по производству
- HR-специалисты от Фабрики
- Директор по аутсорсингу
- Менеджеры от Аутсорсера
- HR-специалисты от Аутсорсера
- Временные сотрудники
- Коменданты
- Мастера от Фабрики
- Мастера от Аутсорсера

## API Endpoints

- `/api/auth/` - Аутентификация
- `/api/factory-plan/` - Планы производства
- `/api/hr-plan/` - HR планы
- `/api/outsourcing-plan/` - Планы аутсорсинга
- `/api/employees/` - База персонала
- `/api/accommodation/` - Проживание
- `/api/factory-fact/` - Факты работы (Фабрика)
- `/api/outsourcing-fact/` - Факты работы (Аутсорсинг)
- `/api/notifications/` - Уведомления
- `/api/telegram/` - Telegram интеграция

## Разработка

### Запуск Celery worker

```bash
celery -A config.celery worker --loglevel=info
```

### Запуск Celery beat (для периодических задач)

```bash
celery -A config.celery beat --loglevel=info
```

## Лицензия

Проект разработан для птицефабрики «Рефтинская».

