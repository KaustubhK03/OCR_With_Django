import cv2
import easyocr
reader = easyocr.Reader(['en'])

img = cv2.imread("sample_data/pan1.jpeg")
h, w = img.shape[:2]
scaling_factor = 1000 / max(h, w)
dimensions = (int(w * scaling_factor), int(h * scaling_factor))
img = cv2.resize(img, dimensions)

img_color = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
gray = cv2.bilateralFilter(gray, 11, 17, 17)
gray = cv2.GaussianBlur(gray, (3, 3), 0)
thresh = cv2.adaptiveThreshold(
    gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY_INV, 31, 15
    )
reader = reader.readtext(thresh, detail=0)
reader