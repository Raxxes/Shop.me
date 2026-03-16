import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()

def send_otp_email(to_email, otp):
    sender_email = os.getenv('MAIL_USERNAME')
    sender_password = os.getenv('MAIL_PASSWORD')
    
    if not sender_email or not sender_password or sender_email == 'your_email@gmail.com':
        print(f"\n{'='*50}")
        print(f"WARNING: Email credentials not configured in .env!")
        print(f"To send real emails, set MAIL_USERNAME and MAIL_PASSWORD.")
        print(f"FALLBACK OTP DISPLAY: OTP for {to_email} is {otp}")
        print(f"{'='*50}\n")
        return False
        
    try:
        msg = MIMEMultipart()
        msg['From'] = f"Shop.me <{sender_email}>"
        msg['To'] = to_email
        msg['Subject'] = 'Shop.me - Password Reset OTP'

        body = f"""
        Hello,
        
        You have requested to reset your password.
        Your OTP is: {otp}
        
        If you did not request this, please ignore this email.
        
        Best regards,
        Shop.me Team
        """
        msg.attach(MIMEText(body, 'plain'))

        # Assuming Gmail SMTP setup by default
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        text = msg.as_string()
        server.sendmail(sender_email, to_email, text)
        server.quit()
        return True
    except Exception as e:
        print(f"\n{'='*50}")
        print(f"Error sending real email: {e}")
        print(f"FALLBACK OTP DISPLAY: OTP for {to_email} is {otp}")
        print(f"{'='*50}\n")
        return False

# Create .env template if not exists to guide the user
env_path = os.path.join(os.path.dirname(__file__), '.env')
if not os.path.exists(env_path):
    try:
        with open(env_path, 'w') as f:
            f.write("MAIL_USERNAME=your_email@gmail.com\n")
            f.write("MAIL_PASSWORD=your_app_password\n")
            f.write("SECRET_KEY=my_super_secret_key\n")
    except:
        pass
