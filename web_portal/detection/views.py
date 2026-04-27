import os
import sys
import base64
import uuid
import json

sys.path.insert(0, r'C:\Users\ELCOT\missing_persons_project\implementation')

from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import MissingPerson
from django.conf import settings
from face_match import match_face
from alert_system import send_email_alert

def home(request):
    return render(request, 'home.html')

def report_missing(request):
    error = None
    if request.method == "POST":
        name = request.POST.get("name")
        age = request.POST.get("age")
        gender = request.POST.get("gender")
        location = request.POST.get("location")
        photo = request.FILES.get("photo")
        description = request.POST.get("description")
        contact_number = request.POST.get("contact_number")
        email = request.POST.get("email")

        existing = MissingPerson.objects.filter(
            name=name, age=age, gender=gender
        ).first()

        if existing:
            error = f"⚠️ {name} is already registered in the system!"
        else:
            MissingPerson.objects.create(
                name=name,
                age=age,
                gender=gender,
                location=location,
                photo=photo,
                description=description,
                contact_number=contact_number,
                email=email
            )
            return redirect("home")

    return render(request, "report.html", {"error": error})

def search_person(request):
    return render(request, "search.html", {"results": []})

def search_ajax(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            webcam_data = data.get("webcam_image")

            if not webcam_data:
                return JsonResponse({"found": False})

            format, imgstr = webcam_data.split(';base64,')
            img_bytes = base64.b64decode(imgstr)
            filename = f"webcam_{uuid.uuid4().hex}.jpg"
            upload_path = os.path.join(settings.MEDIA_ROOT, "search", filename)
            os.makedirs(os.path.dirname(upload_path), exist_ok=True)

            with open(upload_path, "wb") as f:
                f.write(img_bytes)

            db_folder = os.path.join(settings.MEDIA_ROOT, "missing_persons")

            if not os.path.exists(db_folder) or len(os.listdir(db_folder)) == 0:
                return JsonResponse({"found": False, "message": "No records in database"})

            matches = match_face(upload_path, db_folder)

            if matches:
                match = matches[0]
                person = MissingPerson.objects.filter(
                    photo__icontains=match["matched_file"]
                ).first()

                if person:
                    send_email_alert(
                        person.name,
                        person.email,
                        location=person.location,
                        confidence=round((1 - match["distance"]) * 100, 1),
                        contact_number=person.contact_number
                    )
                    return JsonResponse({
                        "found": True,
                        "name": person.name,
                        "age": person.age,
                        "gender": person.gender,
                        "location": person.location,
                        "confidence": round((1 - match["distance"]) * 100, 1),
                        "photo": person.photo.url,
                    })

            return JsonResponse({"found": False})

        except Exception as e:
            return JsonResponse({"found": False, "error": str(e)})

    return JsonResponse({"found": False})
def dashboard(request):
    total_missing = MissingPerson.objects.filter(is_found=False).count()
    total_found = MissingPerson.objects.filter(is_found=True).count()
    total_registered = MissingPerson.objects.count()
    recent_missing = MissingPerson.objects.order_by('-date_reported')[:5]
    
    male_count = MissingPerson.objects.filter(gender="Male").count()
    female_count = MissingPerson.objects.filter(gender="Female").count()
    other_count = MissingPerson.objects.filter(gender="Other").count()

    context = {
        "total_missing": total_missing,
        "total_found": total_found,
        "total_registered": total_registered,
        "recent_missing": recent_missing,
        "male_count": male_count,
        "female_count": female_count,
        "other_count": other_count,
    }
    return render(request, "dashboard.html", context)


import cv2

def search_video(request):
    if request.method == "POST":
        video_file = request.FILES.get("video")
        if not video_file:
            return JsonResponse({"found": False, "error": "No video uploaded"})

        # Save uploaded video
        video_path = os.path.join(settings.MEDIA_ROOT, "videos", video_file.name)
        os.makedirs(os.path.dirname(video_path), exist_ok=True)
        with open(video_path, "wb+") as f:
            for chunk in video_file.chunks():
                f.write(chunk)

        # Process video frame by frame
        cap = cv2.VideoCapture(video_path)
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = 0
        match_found = False
        match_data = None
        match_timestamp = None

        db_folder = os.path.join(settings.MEDIA_ROOT, "missing_persons")

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            # Check every 30th frame to save time
            if frame_count % 5 == 0:
                # Save frame as temp image
                temp_path = os.path.join(settings.MEDIA_ROOT, "search", f"frame_{frame_count}.jpg")
                os.makedirs(os.path.dirname(temp_path), exist_ok=True)
                cv2.imwrite(temp_path, frame)

                # Match face in frame
                try:
                    matches = match_face(temp_path, db_folder)
                    if matches:
                        match = matches[0]
                        person = MissingPerson.objects.filter(
                            photo__icontains=match["matched_file"]
                        ).first()
                        if person:
                            match_found = True
                            # Calculate timestamp
                            seconds = int(frame_count / fps)
                            minutes = seconds // 60
                            seconds = seconds % 60
                            match_timestamp = f"{minutes:02d}:{seconds:02d}"
                            match_data = {
                                "found": True,
                                "name": person.name,
                                "age": person.age,
                                "gender": person.gender,
                                "location": person.location,
                                "confidence": round((1 - match["distance"]) * 100, 1),
                                "photo": person.photo.url,
                                "timestamp": match_timestamp,
                                "frame": frame_count
                            }
                            # Send email alert
                            send_email_alert(
                                person.name,
                                person.email if person.email else "your_gmail@gmail.com",
                                location=person.location,
                                confidence=round((1 - match["distance"]) * 100, 1),
                                contact_number=person.contact_number
                            )
                            break
                except Exception as e:
                    print(f"Frame {frame_count} error: {e}")

            frame_count += 1

        cap.release()

        if match_found:
            return JsonResponse(match_data)
        else:
            return JsonResponse({"found": False})

    return render(request, "search.html", {})
