import smtplib
import ssl
import csv
import time
import logging
from email.message import EmailMessage
from pathlib import Path

# ---------------------- Logging Setup ----------------------
logging.basicConfig(
    filename="email_sender.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ---------------------- Load Recipients ----------------------
def load_recipients(csv_file):
    recipients = []
    with open(csv_file, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            recipients.append(row)  # each row contains Name, Email
    return recipients


# ---------------------- Create Email ----------------------
def create_email(sender_email, recipient_name, recipient_email, subject, message, attachment_path=None):
    email = EmailMessage()
    email["From"] = sender_email
    email["To"] = recipient_email
    email["Subject"] = subject

    # personalize message
    personalized_message = message.replace("{name}", recipient_name)
    email.set_content(personalized_message)

    # Add attachment (optional)
    if attachment_path:
        file_path = Path(attachment_path)
        if file_path.exists():
            email.add_attachment(
                file_path.read_bytes(),
                maintype="application",
                subtype="octet-stream",
                filename=file_path.name
            )
    return email


# ---------------------- Send Email with Retries ----------------------
def send_email_with_retry(email, sender_email, app_password, retries=3, delay=3):
    context = ssl.create_default_context()

    for attempt in range(1, retries + 1):
        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
                server.login(sender_email, app_password)
                server.send_message(email)

            logging.info(f"SUCCESS: Email sent to {email['To']}")
            print(f"✓ Sent to {email['To']}")
            return True

        except Exception as e:
            logging.error(f"ERROR sending to {email['To']}: {e}")
            print(f"✗ Failed to send to {email['To']} (Attempt {attempt})")

            if attempt < retries:
                print("Retrying...")
                time.sleep(delay)

    return False


# ---------------------- Main Automation Function ----------------------
def send_bulk_emails(csv_file, sender_email, app_password, subject, message, attachment=None):
    recipients = load_recipients(csv_file)

    print("\n📧 Starting Email Sending Process...")
    print("-----------------------------------------\n")

    for person in recipients:
        name = person["Name"]
        email = person["Email"]

        msg = create_email(
            sender_email=sender_email,
            recipient_name=name,
            recipient_email=email,
            subject=subject,
            message=message,
            attachment_path=attachment
        )

        send_email_with_retry(msg, sender_email, app_password)

    print("\n✔ Completed sending emails.")
    print("Log saved in email_sender.log")


# ---------------------- Run Script ----------------------
if __name__ == "__main__":
    print("===== Email Sender Bot =====")
    csv_path = input("Enter CSV file path (Name, Email): ").strip()
    sender = input("Enter your Gmail ID: ").strip()
    password = input("Enter your Gmail App Password: ").strip()

    subject = input("Enter email subject: ").strip()
    msg = input("Enter email message (use {name} for personalization): ").strip()
    attach = input("Attachment path (press Enter to skip): ").strip()
    if attach == "":
        attach = None

    send_bulk_emails(csv_path, sender, password, subject, msg, attach)
