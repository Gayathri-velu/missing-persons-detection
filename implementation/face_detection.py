import mediapipe as mp
import cv2

mp_face = mp.solutions.face_detection
mp_draw = mp.solutions.drawing_utils

def detect_face(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None, False
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    with mp_face.FaceDetection(min_detection_confidence=0.5) as face_detection:
        results = face_detection.process(img_rgb)
        if results.detections:
            for detection in results.detections:
                mp_draw.draw_detection(img, detection)
            print("Face detected!")
            return img, True
        else:
            print("No face detected.")
            return img, False