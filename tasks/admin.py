from django.contrib import admin



from .models import Product, CartItem, Pedido

admin.site.register(Product)
admin.site.register(CartItem)
admin.site.register(Pedido)