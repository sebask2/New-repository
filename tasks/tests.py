from django.test import TestCase
from rest_framework.test import APIClient
from .models import Product

class TestProductApi(TestCase):

    def setUp(self):
        self.client = APIClient()

        Product.objects.create(
            nombre="Camiseta",
            descripcion="Negra",
            precio=25000,
            stock=10
        )

    def test_get_productos(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)

