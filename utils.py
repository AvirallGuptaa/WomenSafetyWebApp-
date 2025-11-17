"""
Utility functions for the Women's Safety App
"""
import os
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger(__name__)

def send_emergency_email(user_name, recipient_email, latitude, longitude):
    """
    Send emergency email to the specified recipient
    
    In a production app, this would use a real email service.
    For this MVP, we'll log the email content.
    """
    maps_url = f"https://www.google.com/maps?q={latitude},{longitude}"
    
    # Email content
    subject = "EMERGENCY ALERT!"
    body = f"""
    <html>
    <body>
        <h2>EMERGENCY ALERT!</h2>
        <p><strong>{user_name}</strong> is in danger and needs immediate help!</p>
        <p>Their last known location is: <a href="{maps_url}">VIEW ON GOOGLE MAPS</a></p>
        <p>Please try to contact them or alert local authorities if needed.</p>
        <p>This is an automated emergency alert sent from Women's Safety App.</p>
    </body>
    </html>
    """
    
    # In a real app, we would actually send the email
    # For MVP, we'll log it
    logger.info(f"Emergency email would be sent to {recipient_email}")
    logger.info(f"Subject: {subject}")
    logger.info(f"Body: {body}")
    
    try:
        # Mock sending email - in a real app, this would use a real SMTP service
        # email_password = os.environ.get('EMAIL_PASSWORD')
        # if not email_password:
        #     logger.error("Email password not found in environment variables")
        #     return False
        
        # msg = MIMEMultipart('alternative')
        # msg['Subject'] = subject
        # msg['From'] = 'emergency@womensafetyapp.com'
        # msg['To'] = recipient_email
        # msg.attach(MIMEText(body, 'html'))
        
        # with smtplib.SMTP_SSL('smtp.example.com', 465) as server:
        #     server.login('emergency@womensafetyapp.com', email_password)
        #     server.send_message(msg)
        
        return True
    except Exception as e:
        logger.error(f"Failed to send emergency email: {str(e)}")
        return False

# def send_emergency_sms(user_name, recipient_phone, latitude, longitude):
#     """
#     Send emergency SMS to the specified recipient
    
#     In a production app, this would use a service like Twilio.
#     For this MVP, we'll log the SMS content.
#     """
#     maps_url = f"https://www.google.com/maps?q={latitude},{longitude}"
    
#     # SMS content
#     message = f"EMERGENCY ALERT! {user_name} is in danger and needs help! Location: {maps_url}"
    
#     # In a real app, we would use Twilio API
#     # For MVP, we'll log it
#     logger.info(f"Emergency SMS would be sent to {recipient_phone}")
#     logger.info(f"Message: {message}")
    
#     try:
#         # Mock sending SMS - in a real app, this would use Twilio
#         # twilio_account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
#         # twilio_auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
#         # twilio_phone_number = os.environ.get('TWILIO_PHONE_NUMBER')
        
#         # if not all([twilio_account_sid, twilio_auth_token, twilio_phone_number]):
#         #     logger.error("Twilio credentials not found in environment variables")
#         #     return False
        
#         # from twilio.rest import Client
#         # client = Client(twilio_account_sid, twilio_auth_token)
#         # client.messages.create(
#         #     body=message,
#         #     from_=twilio_phone_number,
#         #     to=recipient_phone
#         # )
        
#         return True
#     except Exception as e:
#         logger.error(f"Failed to send emergency SMS: {str(e)}")
#         return False


def send_emergency_sms(user_name, recipient_phone, latitude, longitude):
    """
    Send emergency SMS to the specified recipient
    
    In a production app, this would use a service like Twilio.
    For this MVP, we'll log the SMS content.
    Send emergency SMS to the specified recipient using Twilio
    """
    maps_url = f"https://www.google.com/maps?q={latitude},{longitude}"
    
    # SMS content
    message = f"EMERGENCY ALERT! {user_name} is in danger and needs help! Location: {maps_url}"
    
    # In a real app, we would use Twilio API
    # For MVP, we'll log it
    logger.info(f"Emergency SMS would be sent to {recipient_phone}")
    logger.info(f"Message: {message}")
    
    try:
        # Mock sending SMS - in a real app, this would use Twilio
        # twilio_account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
        # twilio_auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
        # twilio_phone_number = os.environ.get('TWILIO_PHONE_NUMBER')
        # Get Twilio credentials from environment variables
        twilio_account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
        twilio_auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
        twilio_phone_number = os.environ.get('TWILIO_PHONE_NUMBER')
        
        # if not all([twilio_account_sid, twilio_auth_token, twilio_phone_number]):
        #     logger.error("Twilio credentials not found in environment variables")
        #     return False
        if not all([twilio_account_sid, twilio_auth_token, twilio_phone_number]):
            logger.error("Twilio credentials not found in environment variables")
            return False
        
        # from twilio.rest import Client
        # client = Client(twilio_account_sid, twilio_auth_token)
        # client.messages.create(
        #     body=message,
        #     from_=twilio_phone_number,
        #     to=recipient_phone
        # )
        # Normalize phone number format if needed
        if not recipient_phone.startswith('+'):
            recipient_phone = '+' + recipient_phone
            
        # Send SMS using Twilio
        from twilio.rest import Client
        # client = Client(twilio_account_sid, twilio_auth_token)
        # message_obj = client.messages.create(
        #     body=message,
        #     from_=twilio_phone_number,
        #     to=+918965959798
        # )
        account_sid = twilio_account_sid
        auth_token = twilio_auth_token
        client = Client(account_sid, auth_token)
        message = client.messages.create(
        messaging_service_sid='MG3f65dcc44dbcb61a65ea246a3b4dd794',
        body=message,
        to=recipient_phone
         )
        
        logger.info(f"Emergency SMS sent to {recipient_phone}")
        return True
    except Exception as e:
        logger.error(f"Failed to send emergency SMS: {str(e)}")