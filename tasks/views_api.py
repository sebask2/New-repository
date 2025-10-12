from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
import json
from .models import Persona

# GET: Listar personas
def lista_personas(request):
    if request.method == "GET":
        personas = list(Persona.objects.values())
        return JsonResponse(personas, safe=False)


# POST: Crear persona
@csrf_exempt
def crear_persona(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            persona = Persona.objects.create(
                nombre=data["nombre"],
                edad=data["edad"],
                correo=data["correo"]   # 👈 aquí estaba el error
            )
            return JsonResponse({"id": persona.id, "mensaje": "Persona creada"})
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)


# PUT: Editar persona
@csrf_exempt
def editar_persona(request, pk):
    if request.method == "PUT":
        persona = get_object_or_404(Persona, pk=pk)
        data = json.loads(request.body)
        persona.nombre = data.get("nombre", persona.nombre)
        persona.edad = data.get("edad", persona.edad)
        persona.correo = data.get("correo", persona.correo)   # 👈 corregido
        persona.save()
        return JsonResponse({"mensaje": "Persona actualizada"})


# DELETE: Eliminar persona
@csrf_exempt
def eliminar_persona(request, pk):
    if request.method == "DELETE":
        persona = get_object_or_404(Persona, pk=pk)
        persona.delete()
        return JsonResponse({"mensaje": "Persona eliminada"})
