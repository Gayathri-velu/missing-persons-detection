from deepface import DeepFace
import os

def get_embedding(image_path):
    try:
        embedding = DeepFace.represent(
            img_path=image_path,
            model_name="VGG-Face",
            enforce_detection=False
        )
        return embedding[0]["embedding"]
    except Exception as e:
        print(f"Embedding error: {e}")
        return None

def match_face(uploaded_image, database_folder):
    results = []

    if not os.path.exists(database_folder):
        print("Database folder not found!")
        return results

    files = [f for f in os.listdir(database_folder)
             if f.endswith((".jpg", ".png", ".jpeg"))]

    if not files:
        print("No images in database!")
        return results

    for filename in files:
        db_image_path = os.path.join(database_folder, filename)
        try:
            result = DeepFace.verify(
                img1_path=uploaded_image,
                img2_path=db_image_path,
                model_name="VGG-Face",
                enforce_detection=False,
                distance_metric="cosine",
                threshold=0.6
            )
            print(f"Comparing with {filename}: distance={result['distance']:.4f}, verified={result['verified']}")

            if result["verified"]:
                results.append({
                    "matched_file": filename,
                    "distance": result["distance"]
                })
        except Exception as e:
            print(f"Error comparing with {filename}: {e}")

    return results