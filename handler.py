import os
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any

def create_response(status_code: int, body: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
        "body": json.dumps(body)
    }

def send_email(receiver_email: str, subject: str, body_text: str) -> bool:
    """Send email using SMTP"""
    try:
        message = MIMEMultipart()
        message['From'] = os.environ['EMAIL_FROM']
        message['To'] = receiver_email
        message['Subject'] = subject
        message.attach(MIMEText(body_text, 'plain'))
        
        with smtplib.SMTP(os.environ['EMAIL_PROVIDER'], 587) as server:
            server.starttls()
            server.login(os.environ['EMAIL_USER'], os.environ['EMAIL_PASSWORD'])
            server.send_message(message)
        return True
    except Exception as e:
        print(f"Email sending error: {str(e)}")
        return False

# NEW: SMTP Test Function
def test_smtp_connection():
    """Test SMTP connection independently"""
    try:
        msg = MIMEMultipart()
        msg['Subject'] = 'SMTP Connection Test'
        msg['From'] = os.environ['EMAIL_FROM']
        msg['To'] = os.environ['EMAIL_FROM']  # Sending to yourself for testing
        
        msg.attach(MIMEText("This is a test of the SMTP connection", 'plain'))
        
        with smtplib.SMTP(os.environ['EMAIL_PROVIDER'], 587) as server:
            server.set_debuglevel(1)  # Enable verbose output
            server.starttls()
            server.login(os.environ['EMAIL_USER'], os.environ['EMAIL_PASSWORD'])
            server.send_message(msg)
        return True, "SMTP test succeeded"
    except Exception as e:
        return False, f"SMTP test failed: {str(e)}"

# Updated handler function
def send_email_handler(event, context=None, *args, **kwargs):
    """Main email sending handler"""
    try:
        # Handle test SMTP request
        if event.get('path') == '/test-smtp':
            success, message = test_smtp_connection()
            status_code = 200 if success else 500
            return create_response(status_code, {"status": "success" if success else "error", "message": message})
            
        # Handle normal email request
        if 'body' in event:
            body = json.loads(event['body'])
        else:
            body = event
            
        required_fields = ['receiver_email', 'subject', 'body_text']
        if not all(field in body for field in required_fields):
            return create_response(400, {
                "status": "error",
                "message": "Missing required fields"
            })
            
        if send_email(body['receiver_email'], body['subject'], body['body_text']):
            return create_response(200, {
                "status": "success",
                "message": "Email sent successfully"
            })
        return create_response(500, {
            "status": "error",
            "message": "Failed to send email"
        })
            
    except json.JSONDecodeError:
        return create_response(400, {
            "status": "error",
            "message": "Invalid JSON format"
        })
    except Exception as e:
        return create_response(500, {
            "status": "error",
            "message": f"Internal server error: {str(e)}"
        })

# Lambda handler entry point (kept for backward compatibility)
def handler(event, context):
    return send_email_handler(event, context)