import json
import asyncio
import re
import os
import easyocr
import cv2
from channels.generic.websocket import AsyncWebsocketConsumer
from django.conf import settings

class OCR(AsyncWebsocketConsumer):
    reader = easyocr.Reader(['en'])
    async def connect(self):
        await self.accept()
    async def disconnect(self, close_code):
        pass
    async def receive(self, text_data = None):
        data = json.loads(text_data)
        image_path = data.get('image_path').split('?')[0]
        abs_path = os.path.join(settings.BASE_DIR, image_path.lstrip('/'))

        await self.send_progress(5, "Loading image...")
        img = cv2.imread(abs_path)
        await asyncio.sleep(0.5)

        h, w = img.shape[:2]
        scaling_factor = 1000 / max(h, w)
        dimensions = (int(w * scaling_factor), int(h * scaling_factor))
        img = cv2.resize(img, dimensions)
        await self.send_progress(15, "Resized image...")
        await asyncio.sleep(0.5)

        img_color = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        gray = cv2.cvtColor(img_color, cv2.COLOR_RGB2GRAY)
        await self.send_progress(25, "Converted to grayscale...")
        await asyncio.sleep(0.5)

        gray = cv2.bilateralFilter(gray, 11, 17, 17)
        await self.send_progress(40, "Applied bilateral filter...")
        await asyncio.sleep(0.5)

        gray = cv2.GaussianBlur(gray, (3, 3), 0)
        await self.send_progress(55, "Applied Gaussian blur...")
        await asyncio.sleep(0.5)

        thresh = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV, 31, 15
        )
        await self.send_progress(70, "Applied binary inversion threshold...")
        await asyncio.sleep(0.5)

        await self.send_progress(80, "Running EasyOCR model...")
        await asyncio.sleep(0.5)
        result = self.reader.readtext(thresh, detail=0)

        # Apply logic to extract PAN Card number from result
        for text in result:
            if re.search(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", text):
                pan = re.search(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", text).group()
                print(pan)
                await self.send(json.dumps({
                    "pan_card_number": pan
                }))
            elif re.search(r"^\d{4}\s\d{4}\s\d{4}$", text):
                aadhar = re.search(r"^\d{4}\s\d{4}\s\d{4}$", text).group()
                print(aadhar)
                await self.send(json.dumps({
                    "Aadhaar_Number": aadhar
                }))
        await self.send_progress(100, "Extraction complete!")
        await asyncio.sleep(0.5)
        await self.send(json.dumps({"result": result}))
        await self.close()

    async def send_progress(self, progress, message):
        await self.send(json.dumps({
            "progress": progress,
            "message": message
        }))