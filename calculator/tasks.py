"""
Асинхронная обработка расчетов с использованием threading.
"""
import time
import random
import logging
import requests
import threading
from django.conf import settings
from .utils import calculate_historical_price

logger = logging.getLogger(__name__)


def process_calculation(calculation_data: dict):
    """
    Асинхронная функция для обработки расчета стоимости.
    
    Выполняется с задержкой 5-10 секунд в отдельном потоке,
    затем отправляет результат обратно в основной сервис.
    
    Args:
        calculation_data: Данные для расчета
            - request_id: ID заявки
            - services: список услуг
            - inflation_rate: коэффициент инфляции
            - calculation_year: год расчета
            - callback_url: URL для отправки результата
    """
    try:
        request_id = calculation_data.get('request_id')
        logger.info(f"Начало обработки расчета для заявки {request_id}")
        
        # Имитируем задержку 5-10 секунд
        delay = random.uniform(5, 10)
        logger.info(f"Задержка обработки: {delay:.2f} секунд")
        time.sleep(delay)
        
        # Выполняем расчет
        services = calculation_data.get('services', [])
        inflation_rate = calculation_data.get('inflation_rate', 0.05)
        calculation_year = calculation_data.get('calculation_year', 2025)
        
        calculated_price = calculate_historical_price(
            services=services,
            inflation_rate=inflation_rate,
            calculation_year=calculation_year
        )
        
        logger.info(f"Расчет завершен для заявки {request_id}, стоимость: {calculated_price}")
        
        # Подготовка результата
        result_data = {
            'request_id': request_id,
            'calculated_price': calculated_price,
            'status': 'success'
        }
        
        # Отправляем результат обратно в основной сервис
        callback_url = calculation_data.get('callback_url')
        auth_token = settings.AUTH_TOKEN
        
        logger.info(f"Отправка результата на {callback_url}")
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {auth_token}'
        }
        
        try:
            response = requests.post(
                callback_url,
                json=result_data,
                headers=headers,
                timeout=10
            )
            response.raise_for_status()
            logger.info(f"Результат успешно отправлен для заявки {request_id}")
        except requests.RequestException as e:
            logger.error(f"Ошибка при отправке результата: {str(e)}")
            
    except Exception as e:
        logger.error(f"Ошибка при обработке расчета: {str(e)}")
        # Отправляем информацию об ошибке в основной сервис
        try:
            error_data = {
                'request_id': calculation_data.get('request_id'),
                'status': 'error',
                'error_message': str(e)
            }
            callback_url = calculation_data.get('callback_url')
            headers = {
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {settings.AUTH_TOKEN}'
            }
            requests.post(callback_url, json=error_data, headers=headers, timeout=10)
        except:
            pass


def start_calculation_task(calculation_data: dict) -> str:
    """
    Запускает расчет в отдельном потоке.
    
    Args:
        calculation_data: Данные для расчета
    
    Returns:
        str: ID потока
    """
    thread = threading.Thread(
        target=process_calculation,
        args=(calculation_data,),
        daemon=True
    )
    thread.start()
    return str(thread.ident)
