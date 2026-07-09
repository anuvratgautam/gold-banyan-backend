import random

def generate_otp() -> str:
    # 6 digit OTP
    return str(random.randint(100000, 999999))

def send_sms(phone: str, message: str):
    # Mocking the SMS sending logic for now
    print(f"[SMS MOCK] Sending to {phone}: {message}")
    return True
