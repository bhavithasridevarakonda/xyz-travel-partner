import secrets

from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.utils import timezone

from .models import EmailOTP

def generate_and_send_otp(user):
    # Remove previous OTPs
    EmailOTP.objects.filter(user=user).delete()

    # Generate a secure 6-digit OTP
    otp = f"{secrets.randbelow(1000000):06d}"

    # Calculate expiry
    expires_at = timezone.now() + timedelta(
        minutes=settings.OTP_EXPIRY_MINUTES
    )

    # Store hashed OTP
    EmailOTP.objects.create(
        user=user,
        code_hash=make_password(otp),
        expires_at=expires_at
    )

    # Send OTP email
    send_mail(
        subject="XYZ Travel Partner - Email Verification",
        message=(
            f"Hello {user.full_name},\n\n"
            f"Your verification OTP is: {otp}\n\n"
            f"This OTP expires in {settings.OTP_EXPIRY_MINUTES} minutes.\n"
            "Do not share this code with anyone."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )