from ultralytics import YOLO
from pathlib import Path
from PIL import Image, ImageDraw
import cv2
import numpy as np

class Detector:
    def __init__(self):
        self.current_model = "yolov8m.pt"
        self.model = self.load_model(self.current_model)
    
    def load_model(self, model_name):
        try:
            path = Path(model_name)
            if not path.exists():
                print(f"Модель {model_name} не найдена, стоит по умолчанию yolov8m")
                model_name = "yolov8m.pt"
            return YOLO(model_name)
        except Exception as e:
            print(f"Ошибка {e}")
            return YOLO("yolov8m.pt")
    
    def set_model(self, model_name):
        self.current_model = model_name
        self.model = self.load_model(model_name)
    
    def detect_objects(self, image_path: str):
        results = self.model(image_path)
        names = self.model.names
        detected_objects = set()
        bounding_boxes = []
        
        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls[0])
                confidence = float(box.conf[0])
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                
                class_name = names[cls_id]
                detected_objects.add(class_name)
                
                bounding_boxes.append({
                    'class': class_name,
                    'confidence': confidence,
                    'bbox': [x1, y1, x2, y2]
                })
        
        return sorted(detected_objects), bounding_boxes
    
    def draw_bounding_boxes(self, image_path: str, bounding_boxes: list):
        image = cv2.imread(image_path)
        if image is None:
            return None
        
        for box in bounding_boxes:
            x1, y1, x2, y2 = box['bbox']
            class_name = box['class']
            confidence = box['confidence']

            color = (0, 255, 0)

            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
     
            label = f"{class_name} ({confidence:.2f})"
            cv2.putText(image, label, (x1, y1 - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        return Image.fromarray(image_rgb)