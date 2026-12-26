from django.conf import settings
from django.contrib.auth.hashers import check_password
from django.db import IntegrityError, transaction
from django.utils import timezone

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import User, EmailOTP
from .serializers import (
    RegisterSerializer,
    VerifyOTPSerializer,
    ResendOTPSerializer,
)
from .otp_utils import generate_and_send_otp

class RegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            with transaction.atomic():
                user = serializer.save()
                generate_and_send_otp(user)

            return Response(
                {
                    "detail": "Registration successful. OTP sent to your email.",
                    "user": {
                        "id": user.id,
                        "full_name": user.full_name,
                        "roll_number": user.roll_number,
                        "email": user.email,
                        "phone": user.phone,
                        "gender": user.gender,
                        "is_verified": user.is_verified,
                    }
                },
                status=status.HTTP_201_CREATED
            )

        except IntegrityError:
            return Response(
                {"detail": "An account with these details already exists."},
                status=status.HTTP_409_CONFLICT
            )

class VerifyOTPView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        otp = serializer.validated_data["otp"]

        with transaction.atomic():
            user = User.objects.select_for_update().filter(
                email=email
            ).first()

            if not user:
                return Response(
                    {"detail": "Invalid email or OTP."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if user.is_verified:
                return Response(
                    {"detail": "Email is already verified."},
                    status=status.HTTP_200_OK
                )

            otp_record = EmailOTP.objects.select_for_update().filter(
                user=user
            ).order_by("-id").first()

            if not otp_record:
                return Response(
                    {"detail": "No OTP found. Please request a new OTP."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if otp_record.expires_at <= timezone.now():
                otp_record.delete()

                return Response(
                    {"detail": "OTP has expired. Please request a new one."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if otp_record.attempts >= settings.OTP_MAX_ATTEMPTS:
                return Response(
                    {"detail": "Maximum attempts reached. Request a new OTP."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if not check_password(otp, otp_record.code_hash):
                otp_record.attempts += 1
                otp_record.save(update_fields=["attempts"])

                return Response(
                    {"detail": "Incorrect OTP."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            user.is_verified = True
            user.save(update_fields=["is_verified"])

            EmailOTP.objects.filter(user=user).delete()

        return Response(
            {"detail": "Email verified successfully. Your account is now active."},
            status=status.HTTP_200_OK
        )

class ResendOTPView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = ResendOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        user = User.objects.filter(email=email).first()

        # Generic response avoids revealing whether an email is registered.
        if not user or user.is_verified:
            return Response(
                {"detail": "If the account exists and needs verification, an OTP will be sent."},
                status=status.HTTP_200_OK
            )

        try:
            with transaction.atomic():
                user = User.objects.select_for_update().get(pk=user.pk)
                generate_and_send_otp(user)

        except IntegrityError:
            return Response(
                {"detail": "Unable to generate OTP. Please try again."},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            {"detail": "If the account exists and needs verification, an OTP will be sent."},
            status=status.HTTP_200_OK
        )