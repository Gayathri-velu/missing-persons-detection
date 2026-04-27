import cv2
import numpy as np

def preprocess_image(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None
    img = cv2.resize(img, (224, 224))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = img / 255.0
    return img

def reduce_noise(image_path):
    img = cv2.imread(image_path)
    if img is None:
        return None
    denoised = cv2.GaussianBlur(img, (5, 5), 0)
    return denoised