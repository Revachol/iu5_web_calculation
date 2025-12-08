"""
API views для обработки запросов на расчет.
"""
import logging
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .tasks import start_calculation_task
from .utils import validate_calculation_request

logger = logging.getLogger(__name__)


@api_view(['POST'])
def calculate_price(request):
    """
    Endpoint для приема заявки на расчет стоимости.
    
    Принимает POST запрос с данными:
    {
        "request_id": "123",
        "services": [
            {
                "price": 1000.0,
                "quantity": 2.0,
                "year": 2020
            },
            {
                "price": 500.0,
                "quantity": 3.0,
                "year": 2021
            }
        ],
        "inflation_rate": 0.05,
        "calculation_year": 2025,
        "callback_url": "http://localhost:8080/api/update_calculated_price"
    }
    
    Запускает асинхронную задачу на обработку и сразу возвращает ответ.
    """
    try:
        data = request.data
        logger.info(f"Получен запрос на расчет: {data.get('request_id')}")
        
        # Валидация данных
        is_valid, error_message = validate_calculation_request(data)
        if not is_valid:
            logger.warning(f"Ошибка валидации: {error_message}")
            return Response(
                {
                    'status': 'error',
                    'message': error_message
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Запускаем асинхронную задачу в отдельном потоке
        thread_id = start_calculation_task(data)
        
        logger.info(f"Поток запущен: {thread_id} для заявки {data.get('request_id')}")
        
        return Response(
            {
                'status': 'accepted',
                'message': 'Расчет принят в обработку',
                'request_id': data.get('request_id'),
                'task_id': thread_id
            },
            status=status.HTTP_202_ACCEPTED
        )
        
    except Exception as e:
        logger.error(f"Ошибка при обработке запроса: {str(e)}")
        return Response(
            {
                'status': 'error',
                'message': str(e)
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def health_check(request):
    """
    Endpoint для проверки работоспособности сервиса.
    """
    return Response(
        {
            'status': 'ok',
            'service': 'calculation_service',
            'version': '1.0.0'
        },
        status=status.HTTP_200_OK
    )

