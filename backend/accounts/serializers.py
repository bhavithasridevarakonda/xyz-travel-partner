from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers

from .models import User, StudentRecord

class RegisterSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=100)
    roll_number = serializers.CharField(max_length=20)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=15)
    gender = serializers.ChoiceField(choices=User.Gender.choices)

    password = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )
    confirm_password = serializers.CharField(write_only=True)

    def validate_full_name(self, value):
        return value.strip()

    def validate_roll_number(self, value):
        return value.strip().upper()

    def validate_email(self, value):
        return value.strip().lower()

    def validate_phone(self, value):
        value = value.strip()

        if not value.isdigit() or not 10 <= len(value) <= 15:
            raise serializers.ValidationError(
                "Enter a valid phone number containing 10 to 15 digits."
            )

        return value

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError(
                {"confirm_password": "Passwords do not match."}
            )

        student = StudentRecord.objects.filter(
            roll_number=attrs["roll_number"]
        ).first()

        if not student:
            raise serializers.ValidationError(
                "Student record not found. Check your roll number."
            )

        if (
            student.email.strip().lower() != attrs["email"]
            or student.full_name.strip().casefold()
            != attrs["full_name"].casefold()
            or student.gender != attrs["gender"]
        ):
            raise serializers.ValidationError(
                "Student details do not match college records."
            )

        if User.objects.filter(email=attrs["email"]).exists():
            raise serializers.ValidationError(
                {"email": "An account with this email already exists."}
            )

        if User.objects.filter(
            roll_number=attrs["roll_number"]
        ).exists():
            raise serializers.ValidationError(
                {"roll_number": "This roll number is already registered."}
            )

        if User.objects.filter(phone=attrs["phone"]).exists():
            raise serializers.ValidationError(
                {"phone": "This phone number is already registered."}
            )

        return attrs

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop("confirm_password")
        password = validated_data.pop("password")

        return User.objects.create_user(
            password=password,
            **validated_data
        )

class VerifyOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()
    otp = serializers.RegexField(
        regex=r"^\d{6}$",
        error_messages={
            "invalid": "OTP must contain exactly 6 digits."
        }
    )

    def validate_email(self, value):
        return value.strip().lower()

class ResendOTPSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def validate_email(self, value):
        return value.strip().lower()