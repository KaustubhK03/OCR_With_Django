from django.urls import path

from .consumers import OCR

websocket_urlpatterns = [
    path('ws/ocr/', OCR.as_asgi())
]