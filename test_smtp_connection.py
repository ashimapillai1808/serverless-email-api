import smtplib
from email.mime.text import MIMEText

# Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_FROM = "pillaiashima@gmail.com"
EMAIL_TO = "ashinapillai18@gmail.com"
APP_PASSWORD = "hwli tgwn ybxy rscp"  # Replace with your actual app password

# Create message
msg = MIMEText("This is a DIRECT SMTP TEST email")
msg['Subject'] = 'SMTP Direct Test'
msg['From'] = EMAIL_FROM
msg['To'] = EMAIL_TO

try:
    # Connect and send
    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(EMAIL_FROM, APP_PASSWORD)
        server.send_message(msg)
    print("✅ Email sent successfully!")
except Exception as e:
    print(f"❌ SMTP Error: {str(e)}")