# Инструкция по настройке GitHub репозитория

## Шаги для подключения к GitHub

### 1. Создайте репозиторий на GitHub

1. Перейдите на [GitHub](https://github.com)
2. Нажмите кнопку "New repository"
3. Заполните:
   - Repository name: `reft` (или другое название)
   - Description: "Система управления временным персоналом для птицефабрики Рефтинская"
   - Visibility: выберите Public или Private
   - **НЕ** создавайте README, .gitignore или лицензию (они уже есть в проекте)
4. Нажмите "Create repository"

### 2. Подключите локальный репозиторий к GitHub

Выполните следующие команды в терминале (замените `YOUR_USERNAME` и `YOUR_REPO_NAME` на ваши данные):

```bash
cd "C:\Users\dimah\OneDrive\Рабочий стол\reft"

# Добавьте удаленный репозиторий
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Переименуйте ветку в main (если нужно)
git branch -M main

# Отправьте код на GitHub
git push -u origin main
```

### Альтернативный способ (через SSH)

Если вы используете SSH ключи:

```bash
git remote add origin git@github.com:YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

### 3. Проверка

После успешного выполнения команд, перейдите на страницу вашего репозитория на GitHub и убедитесь, что все файлы загружены.

## Дополнительные команды Git

### Просмотр статуса
```bash
git status
```

### Просмотр истории коммитов
```bash
git log
```

### Добавление изменений и создание нового коммита
```bash
git add .
git commit -m "Описание изменений"
git push
```

### Просмотр удаленных репозиториев
```bash
git remote -v
```

## Настройка .env файла

**ВАЖНО**: Не забудьте создать файл `.env` на основе `.env.example` перед запуском проекта:

```bash
cp .env.example .env
```

Затем отредактируйте `.env` файл и добавьте свои значения для:
- `SECRET_KEY` - сгенерируйте новый секретный ключ Django
- `DB_PASSWORD` - пароль для PostgreSQL
- `TELEGRAM_BOT_TOKEN` - токен вашего Telegram бота

## Следующие шаги

1. Настройте `.env` файл
2. Запустите PostgreSQL и Redis (через Docker или локально)
3. Выполните миграции Django
4. Создайте суперпользователя
5. Запустите backend сервер
6. Запустите frontend приложение
7. Запустите Telegram бота

Подробные инструкции по установке и запуску см. в `README.md`.

