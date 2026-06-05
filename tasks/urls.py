from django.contrib import admin
from django.urls import path

from tasks.views_api import productos  # SOLO lo que realmente existe

urlpatterns = [
    path('admin/', admin.site.urls),

    # productos
    path('productos/', productos, name='productos'),
]