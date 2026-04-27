from deepface import DeepFace
import os

def evaluate_system(test_images_folder, database_folder, threshold=0.6):
    """
    How to use:
    - Create a folder called 'test_images'
    - Put test photos there named like: 'gayathri_test1.jpg'
    - The name before underscore must match registered person's name
    - Run: python evaluate.py
    - Results show in TERMINAL
    """
    TP = 0  # Correct match
    FP = 0  # Wrong match
    FN = 0  # Missed match
    TN = 0  # Correctly no match

    print("\n" + "="*60)
    print("RUNNING EVALUATION...")
    print("="*60)

    for test_file in os.listdir(test_images_folder):
        if not test_file.endswith((".jpg", ".jpeg", ".png")):
            continue

        test_path = os.path.join(test_images_folder, test_file)
        expected = test_file.split("_")[0].lower()

        best_match = None
        best_distance = 1.0

        for db_file in os.listdir(database_folder):
            if not db_file.endswith((".jpg", ".jpeg", ".png")):
                continue
            db_path = os.path.join(database_folder, db_file)
            db_name = db_file.split("_")[0].lower()

            try:
                result = DeepFace.verify(
                    img1_path=test_path,
                    img2_path=db_path,
                    model_name="VGG-Face",
                    enforce_detection=False,
                    distance_metric="cosine"
                )
                if result["distance"] < best_distance:
                    best_distance = result["distance"]
                    best_match = db_name
            except Exception as e:
                continue

        matched = best_distance < threshold
        correct = best_match == expected if best_match else False

        if matched and correct:
            TP += 1
            status = "✅ TRUE POSITIVE"
        elif matched and not correct:
            FP += 1
            status = "❌ FALSE POSITIVE"
        elif not matched:
            registered = any(
                db_file.split("_")[0].lower() == expected
                for db_file in os.listdir(database_folder)
                if db_file.endswith((".jpg", ".jpeg", ".png"))
            )
            if registered:
                FN += 1
                status = "⚠️ FALSE NEGATIVE"
            else:
                TN += 1
                status = "✅ TRUE NEGATIVE"

        confidence = round((1 - best_distance) * 100, 2)
        print(f"\nTest: {test_file}")
        print(f"Expected: {expected} | Matched: {best_match} | Confidence: {confidence}% | {status}")

    # Calculate metrics
    total = TP + FP + FN + TN
    precision = round(TP / (TP + FP) * 100, 2) if (TP + FP) > 0 else 0
    recall = round(TP / (TP + FN) * 100, 2) if (TP + FN) > 0 else 0
    f1 = round(2 * precision * recall / (precision + recall), 2) if (precision + recall) > 0 else 0
    accuracy = round((TP + TN) / total * 100, 2) if total > 0 else 0

    print("\n" + "="*60)
    print("📊 EVALUATION RESULTS")
    print("="*60)
    print(f"Total Tests      : {total}")
    print(f"True Positives   : {TP}  (correct matches)")
    print(f"False Positives  : {FP}  (wrong matches)")
    print(f"False Negatives  : {FN}  (missed matches)")
    print(f"True Negatives   : {TN}  (correctly no match)")
    print("-"*60)
    print(f"Accuracy         : {accuracy}%")
    print(f"Precision        : {precision}%")
    print(f"Recall           : {recall}%")
    print(f"F1-Score         : {f1}%")
    print("="*60)

if __name__ == "__main__":
    # Change these paths to your actual folders
    TEST_FOLDER = r"C:\Users\ELCOT\missing_persons_project\test_images"
    DB_FOLDER = r"C:\Users\ELCOT\missing_persons_project\web_portal\media\missing_persons"

    if not os.path.exists(TEST_FOLDER):
        os.makedirs(TEST_FOLDER)
        print(f"Created test folder: {TEST_FOLDER}")
        print("Add test images named like: personname_test1.jpg")
    else:
        evaluate_system(TEST_FOLDER, DB_FOLDER)