from ultralytics import YOLO
from PIL import Image

# Load pretrained YOLO model
model = YOLO("yolo11n.pt")


def detect_ingredients(image):

    results = model(image)

    detected_items = []

    for result in results:
        for box in result.boxes:

            class_id = int(box.cls[0])
            confidence = float(box.conf[0])

            item = model.names[class_id]

            if confidence > 0.35:
                detected_items.append(item)

    return list(set(detected_items))