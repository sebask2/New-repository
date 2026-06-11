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
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Pedido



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



def pagar(request):
    carrito = request.session.get('carrito', {})

    if not carrito:
        return HttpResponse("El carrito está vacío.")

    ids = list(map(int, carrito.keys()))
    productos = Product.objects.filter(id__in=ids)

    items_mp = []
    total = 0   # 🔥 IMPORTANTE

    for p in productos:
        cantidad = carrito[str(p.id)]
        subtotal = p.precio * cantidad
        total += subtotal   # 🔥 sumar total

        items_mp.append({
            "title": p.nombre,
            "quantity": int(cantidad),
            "currency_id": "COP",
            "unit_price": float(p.precio)
        })

    # 🔥 AQUÍ VA EL PEDIDO (ESTE ES EL LUGAR CORRECTO)
    pedido = Pedido.objects.create(
        usuario=request.user,
        total=total,
        payment_id="pendiente",
        estado="Pendiente"
    )

    sdk = mercadopago.SDK(settings.MERCADOPAGO_ACCESS_TOKEN)

    preference_data = {
        "items": items_mp,
        "back_urls": {
            "success": "http://localhost:8000/productos/",
            "failure": "http://localhost:8000/checkout/",
            "pending": "http://localhost:8000/checkout/"
        },
        "notification_url": "https://ambition-good-keg.ngrok-free.dev/webhook/"
    }

    response = sdk.preference().create(preference_data)
    print("RESPUESTA MERCADOPAGO:", response)
    print("PREFERENCE ID:", response.get("response", {}).get("id"))

    preference = response.get("response", {})
    init_point = preference.get("init_point")

    if not init_point:
        return HttpResponse(f"Error Mercado Pago: {preference}")

    return redirect(init_point)



@csrf_exempt
def webhook(request):
    print("=== NOTIFICACIÓN MERCADO PAGO ===")
    print("Método:", request.method)
    print("GET:", request.GET)
    print("BODY:", request.body)

    from .models import Pedido

    pago_id = request.GET.get("data.id") or request.GET.get("id")

    if not pago_id:
        return JsonResponse({"status": "no payment"})

    # 🔥 BUSCAR PEDIDO EXISTENTE
    pedido = Pedido.objects.filter(payment_id="pendiente").first()

    if pedido:
        pedido.payment_id = pago_id
        pedido.estado = "Pagado"
        pedido.save()

    return JsonResponse({"status": "ok"})