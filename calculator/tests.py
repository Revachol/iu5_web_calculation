"""
Тесты для сервиса расчетов.
"""
from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from .utils import calculate_historical_price, validate_calculation_request


class CalculationUtilsTestCase(TestCase):
    """Тесты для утилит расчета."""
    
    def test_calculate_historical_price_basic(self):
        """Тест базового расчета стоимости."""
        services = [
            {'price': 1000.0, 'quantity': 2.0, 'year': 2020},
            {'price': 500.0, 'quantity': 3.0, 'year': 2021},
        ]
        inflation_rate = 0.05
        calculation_year = 2025
        
        result = calculate_historical_price(services, inflation_rate, calculation_year)
        
        # Базовая стоимость: 1000*2 + 500*3 = 3500
        # Средний год: (2020 + 2021) / 2 = 2020.5
        # Коэффициент: (1.05)^(2025-2020.5) = (1.05)^4.5 ≈ 1.2462
        # Итого: 3500 * 1.2462 ≈ 4361.7
        self.assertIsInstance(result, float)
        self.assertGreater(result, 3500)
        self.assertAlmostEqual(result, 4361.70, places=0)
    
    def test_calculate_historical_price_empty_services(self):
        """Тест расчета с пустым списком услуг."""
        services = []
        inflation_rate = 0.05
        calculation_year = 2025
        
        result = calculate_historical_price(services, inflation_rate, calculation_year)
        
        self.assertEqual(result, 0.0)
    
    def test_validate_calculation_request_valid(self):
        """Тест валидации корректного запроса."""
        data = {
            'request_id': '123',
            'services': [
                {'price': 1000.0, 'quantity': 2.0, 'year': 2020},
            ],
            'inflation_rate': 0.05,
            'calculation_year': 2025,
            'callback_url': 'http://localhost:8080/api/callback'
        }
        
        is_valid, error_message = validate_calculation_request(data)
        
        self.assertTrue(is_valid)
        self.assertEqual(error_message, "")
    
    def test_validate_calculation_request_missing_field(self):
        """Тест валидации запроса с отсутствующим полем."""
        data = {
            'request_id': '123',
            'services': [
                {'price': 1000.0, 'quantity': 2.0, 'year': 2020},
            ],
            'inflation_rate': 0.05,
            # Отсутствует calculation_year
            'callback_url': 'http://localhost:8080/api/callback'
        }
        
        is_valid, error_message = validate_calculation_request(data)
        
        self.assertFalse(is_valid)
        self.assertIn('calculation_year', error_message)


class CalculateAPITestCase(APITestCase):
    """Тесты для API endpoint'ов."""
    
    def test_health_check(self):
        """Тест health check endpoint."""
        response = self.client.get('/api/health/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'ok')
    
    def test_calculate_price_valid_request(self):
        """Тест отправки корректного запроса на расчет."""
        data = {
            'request_id': 'test-123',
            'services': [
                {'price': 1000.0, 'quantity': 2.0, 'year': 2020},
            ],
            'inflation_rate': 0.05,
            'calculation_year': 2025,
            'callback_url': 'http://localhost:8080/api/callback'
        }
        
        response = self.client.post('/api/calculate/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_202_ACCEPTED)
        self.assertEqual(response.data['status'], 'accepted')
        self.assertIn('task_id', response.data)
        self.assertEqual(response.data['request_id'], 'test-123')
    
    def test_calculate_price_invalid_request(self):
        """Тест отправки некорректного запроса на расчет."""
        data = {
            'request_id': 'test-123',
            'services': [],  # Пустой список услуг
            'inflation_rate': 0.05,
            'calculation_year': 2025,
            'callback_url': 'http://localhost:8080/api/callback'
        }
        
        response = self.client.post('/api/calculate/', data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['status'], 'error')

