from django.contrib import admin

from .models import JoinRequest, Message, Participant, TravelPlan


@admin.register(TravelPlan)
class TravelPlanAdmin(admin.ModelAdmin):
    list_display = ("source", "destination", "departure_at", "initiator", "status", "late_cancel")
    list_filter = ("status", "late_cancel", "female_only")


@admin.register(JoinRequest)
class JoinRequestAdmin(admin.ModelAdmin):
    list_display = ("plan", "requester", "status", "created_at")
    list_filter = ("status",)


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ("plan", "user", "is_active", "joined_at")


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("plan", "sender", "text", "created_at")