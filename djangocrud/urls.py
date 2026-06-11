

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from tasks import views_api
from tasks import views




urlpatterns = [
    path('admin/', admin.site.urls),

    # HOME Y AUTENTICACIÓN
    path("", views.home, name="home"),
    path("signup/", views.signup, name="signup"),
    path('productos/', views_api.productos, name='productos'),
    path("logout/", views.signout, name="logout"),
    path("signin/", views.signin, name="signin"),

    # PRODUCTOS Y CARRITO
    path('productos/', views_api.productos, name='productos'),
    path("carrito/", views_api.carrito, name="carrito"),
    path('agregar-carrito/<int:producto_id>/', views_api.agregar_carrito, name='agregar_carrito'),
    path('eliminar-carrito/<int:producto_id>/', views_api.eliminar_carrito, name='eliminar_carrito'),
    
     # CHECKOUT (IMPORTANTE)
    path("checkout/", views_api.checkout, name="checkout"),

    # API
    path("api/", include("tasks.urls")),

    #pagar
    path("pagar/", views_api.pagar, name="pagar"),

    # webhook Mercado Pago

    path("webhook/", views_api.webhook, name="webhook"),
   
   

    
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

    


