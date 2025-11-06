import pyotp
import qrcode
import io
import base64
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from twilio.rest import Client
from rich.console import Console

console = Console()

class OTPService:
    def __init__(self):
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.smtp_username = os.getenv('SMTP_USERNAME', '')
        self.smtp_password = os.getenv('SMTP_PASSWORD', '')
        self.twilio_account_sid = os.getenv('TWILIO_ACCOUNT_SID', '')
        self.twilio_auth_token = os.getenv('TWILIO_AUTH_TOKEN', '')
        self.twilio_phone_number = os.getenv('TWILIO_PHONE_NUMBER', '')
    
    def generate_totp_secret(self):
        return pyotp.random_base32()
    
    def get_totp_uri(self, username, secret):
        return pyotp.totp.TOTP(secret).provisioning_uri(
            name=username,
            issuer_name='SecureSSH Demo'
        )
    
    def generate_qr_code(self, uri):
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(uri)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/png;base64,{img_base64}"
    
    def verify_totp(self, secret, code):
        totp = pyotp.TOTP(secret)
        return totp.verify(code, valid_window=1)
    
    def generate_numeric_otp(self):
        import random
        return ''.join([str(random.randint(0, 9)) for _ in range(6)])
    
    def send_email_otp(self, email, code, username):
        if not self.smtp_username or not self.smtp_password:
            console.print("[yellow]⚠ SMTP credentials not configured. OTP code would be:[/yellow]", code)
            return True
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.smtp_username
            msg['To'] = email
            msg['Subject'] = 'Your SSH Login OTP Code'
            
            body = f"""
Hello {username},

Your one-time password for SSH login is: {code}

This code will expire in 5 minutes.

If you did not request this code, please ignore this email.

Best regards,
SecureSSH Demo Team
"""
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            server.send_message(msg)
            server.quit()
            
            console.print(f"[green]✓ Email OTP sent to {email}[/green]")
            return True
        except Exception as e:
            console.print(f"[red]✗ Failed to send email: {e}[/red]")
            console.print(f"[yellow]OTP code for debugging: {code}[/yellow]")
            return False
    
    def send_sms_otp(self, phone_number, code, username):
        if not self.twilio_account_sid or not self.twilio_auth_token:
            console.print("[yellow]⚠ Twilio credentials not configured. OTP code would be:[/yellow]", code)
            return True
        
        try:
            client = Client(self.twilio_account_sid, self.twilio_auth_token)
            message = client.messages.create(
                body=f"Your SecureSSH OTP code is: {code}. Valid for 5 minutes.",
                from_=self.twilio_phone_number,
                to=phone_number
            )
            console.print(f"[green]✓ SMS OTP sent to {phone_number}[/green]")
            return True
        except Exception as e:
            console.print(f"[red]✗ Failed to send SMS: {e}[/red]")
            console.print(f"[yellow]OTP code for debugging: {code}[/yellow]")
            return False
    
    def get_otp_expiry(self):
        return datetime.utcnow() + timedelta(minutes=5)

otp_service = OTPService()
