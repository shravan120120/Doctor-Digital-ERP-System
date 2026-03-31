# sms sending function using twilio
import os
from twilio.rest import Client

def send_sms(phone_number, message_body):
    # cleaning the phone number
    phone_number = "".join(c for c in phone_number if c.isdigit() or c == "+")
    if phone_number and not phone_number.startswith("+"):
        phone_number = "+91" + phone_number
    
    if not phone_number:
        print("[SMS Error] No phone number provided. Skipping SMS.")
        return False

    from dotenv import dotenv_values
    env_path = os.path.join(os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), '.env')
    config = dotenv_values(env_path)

    account_sid = config.get("TWILIO_ACCOUNT_SID")
    auth_token = config.get("TWILIO_AUTH_TOKEN")
    twilio_number = config.get("TWILIO_PHONE_NUMBER")

    # if twilio keys not found then just print the message
    if not account_sid or not auth_token or not twilio_number:
        print("\n" + "="*50)
        print("[SIMULATED SMS - NO TWILIO API KEYS FOUND]")
        print("To: " + phone_number)
        print("Message:\n" + message_body)
        print("="*50 + "\n")
        return True

    try:
        print("[SMS Gateway] Sending Twilio SMS to " + phone_number + "...")
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            body=message_body,
            from_=twilio_number,
            to=phone_number
        )
        print("[SMS SUCCESS] Message SID: " + str(message.sid))
        return True
    except Exception as e:
        print("[SMS FAILED] Twilio error: " + str(e))
        return False

if __name__ == "__main__":
    send_sms("+1234567890", "Test Twilio Appointment Message")
