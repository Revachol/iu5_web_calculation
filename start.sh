#!/bin/bash

# Скрипт для запуска сервиса расчетов

echo "Starting Calculation Service..."

# Проверяем наличие .env файла
if [ ! -f .env ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
fi

# Создаем виртуальное окружение, если его нет
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Активируем виртуальное окружение
source venv/bin/activate

# Устанавливаем зависимости
echo "Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "======================================"
echo "Setup complete!"
echo "======================================"
echo ""
echo "To start the service, run:"
echo "  python manage.py runserver 8000"
echo ""
echo "Service will be available at http://localhost:8000"
echo ""

