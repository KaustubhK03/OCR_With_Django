import os
from django.conf import settings
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

# Create your views here.
def home(request):
    return render(request, 'ocrfrontend/home.html')

@csrf_exempt
def upload_image(request):
    if request.method == "POST" and request.FILES.get('image'):
        file = request.FILES['image']
        save_path = os.path.join(settings.MEDIA_ROOT, file.name)
        with open(save_path, 'wb+') as destination:
            for chunk in file.chunks():
                destination.write(chunk)
        return JsonResponse({'image_path': f'/cv_images/{file.name}'})
    return JsonResponse({'error': 'invalid request'}, status=400)