from django.conf import settings
from django.db import models
from django.utils import timezone

from .places import PLACE_CHOICES


class TravelPlan(models.Model):
    class Status(models.TextChoices):
        OPEN = "OPEN"
        FULL = "FULL"
        CANCELLED = "CANCELLED"
        COMPLETED = "COMPLETED"
        EXPIRED = "EXPIRED"

    initiator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="initiated_plans")
    source = models.CharField(max_length=50, choices=PLACE_CHOICES)
    destination = models.CharField(max_length=50, choices=PLACE_CHOICES)
    pickup_point = models.CharField(max_length=120)
    departure_at = models.DateTimeField()
    max_members = models.PositiveSmallIntegerField()
    female_only = models.BooleanField(default=False)
    total_fare = models.DecimalField(max_digits=8, decimal_places=2)
    luggage_note = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    cancel_reason = models.CharField(max_length=200, blank=True)
    late_cancel = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(max_members__gte=2, max_members__lte=4), name="plan_members_2_to_4"),
            models.CheckConstraint(condition=~models.Q(source=models.F("destination")), name="plan_places_differ"),
            models.CheckConstraint(condition=models.Q(total_fare__gt=0), name="plan_fare_positive"),
        ]
        indexes = [
            models.Index(fields=["source", "destination", "departure_at"], name="plan_search_idx"),
            models.Index(fields=["status", "departure_at"], name="plan_status_idx"),
        ]

    def __str__(self):
        return f"{self.source} to {self.destination} ({self.departure_at:%d %b %H:%M} UTC)"


class JoinRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING"
        ACCEPTED = "ACCEPTED"
        DECLINED = "DECLINED"
        WITHDRAWN = "WITHDRAWN"
        EXPIRED = "EXPIRED"

    plan = models.ForeignKey(TravelPlan, on_delete=models.CASCADE, related_name="join_requests")
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="join_requests")
    luggage_count = models.PositiveSmallIntegerField(default=0)
    message = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["plan", "requester"],
                condition=models.Q(status__in=["PENDING", "ACCEPTED"]),
                name="one_live_request_per_plan",
            ),
        ]


class Participant(models.Model):
    plan = models.ForeignKey(TravelPlan, on_delete=models.CASCADE, related_name="participants")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="participations")
    is_active = models.BooleanField(default=True)
    joined_at = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["plan", "user"], name="one_participant_per_plan"),
        ]


class Message(models.Model):
    plan = models.ForeignKey(TravelPlan, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="sent_messages")
    text = models.TextField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["plan", "created_at"], name="message_plan_idx")]