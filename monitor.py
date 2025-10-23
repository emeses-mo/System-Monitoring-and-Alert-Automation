import psutil
import time
import csv
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ====== CONFIGURATION ======
CPU_THRESHOLD = 80
MEM_THRESHOLD = 80
DISK_THRESHOLD = 90
INTERVAL = 5
LOG_FILE = "logs/system_metrics.csv"

# Email Settings
SENDER_EMAIL = "kiyubithesecretservice@gmail.com"
SENDER_PASSWORD = "vvewdlqpyczttpiw"
RECEIVER_EMAIL = "reach.mohsameer@gmail.com"  # or another address
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
# ============================

def send_email(subject, body):
    """Send alert email."""
    try:
        msg = MIMEMultipart()
        msg["From"] = SENDER_EMAIL
        msg["To"] = RECEIVER_EMAIL
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
        print(f"[EMAIL SENT] {subject}")
    except Exception as e:
        print(f"[EMAIL ERROR] {e}")

# Initialize CSV file
with open(LOG_FILE, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Timestamp", "CPU_Usage", "Memory_Usage", "Disk_Usage", "Alert"])

print("Monitoring started... (Ctrl+C to stop)\n")

while True:
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage('/').percent
    alert_messages = []

    if cpu > CPU_THRESHOLD:
        alert_messages.append(f"High CPU Usage: {cpu}%")
    if mem > MEM_THRESHOLD:
        alert_messages.append(f"High Memory Usage: {mem}%")
    if disk > DISK_THRESHOLD:
        alert_messages.append(f"Low Disk Space: {disk}%")

    alert_text = " | ".join(alert_messages)

    # Log entry
    with open(LOG_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now(), cpu, mem, disk, alert_text])

    if alert_text:
        print(f"[ALERT] {datetime.now()} - {alert_text}")
        subject = "System Alert Triggered 🚨"
        body = f"Timestamp: {datetime.now()}\n\n{alert_text}"
        send_email(subject, body)
    else:
        print(f"{datetime.now()} - CPU:{cpu}% MEM:{mem}% DISK:{disk}%")

    time.sleep(INTERVAL)
