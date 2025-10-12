from django.urls import path
from . import views_api

urlpatterns = [
    path('', views_api.lista_personas, name='lista_personas'),
    path('nuevo/', views_api.crear_persona, name='crear_persona'),
    path('editar/<int:pk>/', views_api.editar_persona, name='editar_persona'),
    path('eliminar/<int:pk>/', views_api.eliminar_persona, name='eliminar_persona'),
]
