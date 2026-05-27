from django.shortcuts import render, redirect
from .models import Product
from django.http import HttpResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Product
from django.conf import settings
import mercadopago

sdk = mercadopago.SDK(settings.MERCADOPAGO_ACCESS_TOKEN)

def home(request):
    return HttpResponse("Inicio")

# 📦 MOSTRAR PRODUCTOS
def productos(request):

    query = request.GET.get('q')

    if query:
        productos = Product.objects.filter(nombre__icontains=query)
    else:
        productos = Product.objects.all()

    carrito = request.session.get('carrito', {})

    ids = list(map(int, carrito.keys()))
    productos_carrito = Product.objects.filter(id__in=ids)

    items = []
    total = 0

    for p in productos_carrito:

        cantidad = carrito[str(p.id)]
        subtotal = p.precio * cantidad
        total += subtotal

        items.append({
            "producto": p,
            "cantidad": cantidad
        })

    return render(request, "productos.html", {
        "productos": productos,
        "items": items,
        "total": total
    })


# 🛒 AGREGAR AL CARRITO
def agregar_carrito(request, producto_id):
    carrito = request.session.get('carrito', {})

    producto_id = str(producto_id)

    if producto_id in carrito:
        carrito[producto_id] += 1
    else:
        carrito[producto_id] = 1

    request.session['carrito'] = carrito

    return redirect('productos')


# ❌ ELIMINAR DEL CARRITO
def eliminar_carrito(request, producto_id):

    carrito = request.session.get('carrito', {})

    producto_id = str(producto_id)

    if producto_id in carrito:
        del carrito[producto_id]

    request.session['carrito'] = carrito

    return redirect('productos')


# 🛒 VER CARRITO
def carrito(request):
    carrito = request.session.get('carrito', {})

    ids = list(map(int, carrito.keys()))
    productos = Product.objects.filter(id__in=ids)

    items = []
    total = 0

    for p in productos:
        cantidad = carrito[str(p.id)]
        subtotal = p.precio * cantidad
        total += subtotal

        items.append({
            "producto": p,
            "cantidad": cantidad,
            "subtotal": subtotal
        })

    return render(request, "carrito.html", {
        "items": items,
        "total": total
    })



@login_required
def checkout(request):

    carrito = request.session.get('carrito', {})

    ids = list(map(int, carrito.keys()))
    productos = Product.objects.filter(id__in=ids)

    items = []
    total = 0

    for p in productos:
        cantidad = carrito[str(p.id)]
        subtotal = p.precio * cantidad
        total += subtotal

        items.append({
            "producto": p,
            "cantidad": cantidad,
            "subtotal": subtotal
        })

    return render(request, "checkout.html", {
        "items": items,
        "total": total,
    })


# 💳 FUNCIÓN DE PAGO CON MERCADO PAGO
def pagar(request):
    import mercadopago
    from django.conf import settings
    from django.shortcuts import redirect
    from django.http import HttpResponse

    carrito = request.session.get('carrito', {})

    # Validar que el carrito no esté vacío
    if not carrito:
        return HttpResponse("El carrito está vacío.")

    ids = list(map(int, carrito.keys()))
    productos = Product.objects.filter(id__in=ids)

    items_mp = []

    for p in productos:
        cantidad = carrito[str(p.id)]

        items_mp.append({
            "title": p.nombre,
            "quantity": int(cantidad),
            "currency_id": "COP",
            "unit_price": float(p.precio)
        })

    # Inicializar SDK
    sdk = mercadopago.SDK(settings.MERCADOPAGO_ACCESS_TOKEN)

    # Datos de la preferencia
    preference_data = {
        "items": items_mp,
        "back_urls": {
            "success": "http://localhost:8000/productos/",
            "failure": "http://localhost:8000/checkout/",
            "pending": "http://localhost:8000/checkout/"
        },
        "auto_return": "approved"
    }

    # Crear preferencia
    response = sdk.preference().create(preference_data)

    # Respuesta de Mercado Pago
    data = response.get("response", {})

    # Si no existe init_point, mostrar el error exacto
    if "init_point" not in data:
        return HttpResponse(f"Error de Mercado Pago:<br><pre>{data}</pre>")

    # Redirigir al checkout de Mercado Pago
    return redirect(data["init_point"])