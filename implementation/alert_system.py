import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

def send_email_alert(person_name, receiver_email, location="Unknown", confidence=None, contact_number="N/A"):
    sender_email = "email "
    password = "email pass"

    now = datetime.now()
    date_time = now.strftime("%d-%m-%Y %H:%M")

    subject = f"Missing Person Found: {person_name}"

    body = (
        "Dear Sir/Madam,\n\n"
        "We are pleased to inform you that the missing person you were concerned about has been found. "
        "The person was located via camera footage, and we have identified their whereabouts.\n\n"
        "Here are the details:\n\n"
        f"Name: {person_name}\n"
        f"Date and Time of Sighting: {date_time}\n"
        f"Location: {location}\n"
        f"Contact Number: {contact_number}\n"
        f"Match Confidence: {confidence}%\n\n"
        "We understand the relief this news must bring to you. "
        "If you have any further questions or require more information, "
        "please do not hesitate to reach out to us.\n\n"
        "Thank you for your cooperation and concern in this matter.\n\n"
        "Sincerely,\n"
        "Missing Persons Detection System\n"
        "Powered by AI and Machine Learning\n\n"
        "Note: AI can make mistakes, so please double-check before taking action."
    )

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, msg.as_string())
        server.quit()
        print(f"✅ Alert email sent for {person_name}!")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")