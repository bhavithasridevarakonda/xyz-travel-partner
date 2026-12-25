from django.db import transaction
from django.utils import timezone

from moderation.models import Notification
from trips.models import JoinRequest, Participant, TravelPlan


def notify(user_ids, text):
    Notification.objects.bulk_create(
        [Notification(recipient_id=user_id, text=text) for user_id in user_ids]
    )


@transaction.atomic
def suspend_user(user):
    user.is_active = False
    user.save(update_fields=["is_active"])

    now = timezone.now()
    upcoming = TravelPlan.objects.select_for_update().filter(
        status__in=["OPEN", "FULL"], departure_at__gt=now
    )

    # Plans they started are cancelled
    for plan in upcoming.filter(initiator=user):
        members = plan.participants.filter(is_active=True).exclude(user=user)
        pending = plan.join_requests.filter(status="PENDING")
        affected = set(members.values_list("user_id", flat=True))
        affected.update(pending.values_list("requester_id", flat=True))
        pending.update(status="DECLINED")
        plan.status = "CANCELLED"
        plan.cancel_reason = "Initiator account suspended"
        plan.save(update_fields=["status", "cancel_reason"])
        notify(affected, f"Trip {plan.source} to {plan.destination} was cancelled.")

    # Plans they joined get the seat back
    joined = Participant.objects.filter(user=user, is_active=True).values("plan_id")
    for plan in upcoming.filter(pk__in=joined).exclude(initiator=user):
        plan.participants.filter(user=user).update(is_active=False)
        plan.status = "OPEN"
        plan.save(update_fields=["status"])
        others = plan.participants.filter(is_active=True).values_list("user_id", flat=True)
        notify(others, f"A member left your trip {plan.source} to {plan.destination}.")

    JoinRequest.objects.filter(
        requester=user,
        status__in=["PENDING", "ACCEPTED"],
        plan__departure_at__gt=now,
    ).update(status="WITHDRAWN")