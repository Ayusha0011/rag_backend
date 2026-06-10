import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.config import EMAIL_ADDRESS, EMAIL_PASSWORD
from app.services.metadata_store import save_booking


def send_confirmation_email(full_name: str, email: str, date: str, time: str) -> bool:
    try:
        msg = MIMEMultipart()
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = email
        msg["Subject"] = "Interview Booking Confirmation"

        body = f"""
Dear {full_name},

Your interview has been successfully booked.

Details:
- Name: {full_name}
- Email: {email}
- Date: {date}
- Time: {time}

We look forward to speaking with you.

Best regards,
RAG Backend Team
        """

        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.ehlo()
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.sendmail(EMAIL_ADDRESS, email, msg.as_string())

        print(f"Confirmation email sent to {email}")
        return True

    except Exception as e:
        print(f"Email sending failed: {e}")
        return False


def book_interview(full_name: str, email: str, date: str, time: str) -> dict:
    save_booking(full_name=full_name, email=email, date=date, time=time)
    email_sent = send_confirmation_email(full_name, email, date, time)

    return {
        "status": "success",
        "message": f"Interview booked for {full_name} on {date} at {time}",
        "email_sent": email_sent
    }


if __name__ == "__main__":
    result = book_interview(
        full_name="Ayusha Adhikari",
        email="isayarambhakodidi@gmail.com",
        date="2025-07-01",
        time="10:00 AM"
    )
    print(result)