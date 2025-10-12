from django.db import models


class Persona(models.Model):
    nombre = models.CharField(max_length=100)
    edad = models.PositiveIntegerField()  # Solo números positivos
    correo = models.EmailField(unique=True)

    def __str__(self):
        return f"{self.nombre} ({self.correo})"


class Product(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    imagen = models.URLField(blank=True)  # URL de imagen del producto
    stock = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.nombre