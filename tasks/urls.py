from django.contrib import admin
from django.urls import path
from tasks.views_api import productos   # 👈 CORRECTO

from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('productos/', productos, name='productos'),
]

