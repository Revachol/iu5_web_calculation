"""
Утилиты для расчета стоимости с учетом исторического индекса цен.
"""
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


def calculate_historical_price(
    services: List[Dict[str, Any]],
    inflation_rate: float,
    calculation_year: int
) -> float:
    """
    Рассчитывает итоговую стоимость с учетом исторического индекса цен.
    
    Формула: ИТОГОВАЯ_СТОИМОСТЬ = Σ(Цена_услуги_i × Количество_i) × (1 + Инфляция)^(Год_расчета - Средний_год_услуг)
    
    Args:
        services: Список услуг с полями:
            - price: float - цена услуги
            - quantity: float - количество
            - year: int - год услуги
        inflation_rate: float - коэффициент инфляции (например, 0.05 для 5%)
        calculation_year: int - год, на который делается расчет
    
    Returns:
        float: Итоговая стоимость
    """
    if not services:
        logger.warning("Список услуг пуст")
        return 0.0
    
    # Рассчитываем базовую стоимость: Σ(Цена_услуги_i × Количество_i)
    base_cost = sum(
        service.get('price', 0) * service.get('quantity', 0)
        for service in services
    )
    
    logger.info(f"Базовая стоимость: {base_cost}")
    
    # Рассчитываем средний год услуг
    total_years = sum(service.get('year', calculation_year) for service in services)
    average_year = total_years / len(services)
    
    logger.info(f"Средний год услуг: {average_year}")
    logger.info(f"Год расчета: {calculation_year}")
    
    # Рассчитываем разницу лет
    year_difference = calculation_year - average_year
    
    # Применяем формулу инфляции: (1 + Инфляция)^(Год_расчета - Средний_год_услуг)
    inflation_multiplier = (1 + inflation_rate) ** year_difference
    
    logger.info(f"Коэффициент инфляции: {inflation_multiplier}")
    
    # Итоговая стоимость
    final_cost = base_cost * inflation_multiplier
    
    logger.info(f"Итоговая стоимость: {final_cost}")
    
    return round(final_cost, 2)


def validate_calculation_request(data: Dict[str, Any]) -> tuple[bool, str]:
    """
    Валидирует запрос на расчет.
    
    Args:
        data: Данные запроса
    
    Returns:
        tuple: (is_valid, error_message)
    """
    required_fields = ['request_id', 'services', 'inflation_rate', 'calculation_year', 'callback_url']
    
    for field in required_fields:
        if field not in data:
            return False, f"Отсутствует обязательное поле: {field}"
    
    services = data.get('services', [])
    if not isinstance(services, list) or len(services) == 0:
        return False, "Список услуг должен содержать хотя бы одну услугу"
    
    for idx, service in enumerate(services):
        if not isinstance(service, dict):
            return False, f"Услуга {idx} должна быть объектом"
        
        service_required_fields = ['price', 'quantity', 'year']
        for field in service_required_fields:
            if field not in service:
                return False, f"Услуга {idx}: отсутствует поле {field}"
        
        try:
            float(service['price'])
            float(service['quantity'])
            int(service['year'])
        except (ValueError, TypeError):
            return False, f"Услуга {idx}: некорректный тип данных"
    
    try:
        float(data['inflation_rate'])
        int(data['calculation_year'])
    except (ValueError, TypeError):
        return False, "Некорректный тип данных для inflation_rate или calculation_year"
    
    return True, ""

