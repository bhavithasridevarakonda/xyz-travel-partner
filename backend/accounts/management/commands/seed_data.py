from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import StudentRecord, User
from trips.models import JoinRequest, Participant, TravelPlan

STUDENTS = [
    ("XYZ001", "Demo Asha", "asha@example.com", "0000000001", "F"),
    ("XYZ002", "Demo Ravi", "ravi@example.com", "0000000002", "M"),
    ("XYZ003", "Demo Meena", "meena@example.com", "0000000003", "F"),
    ("XYZ004", "Demo Kiran", "kiran@example.com", "0000000004", "M"),
]


class Command(BaseCommand):
    help = "Create fake students and travel plans for development"

    def add_arguments(self, parser):
        parser.add_argument("--password", required=True, help="Password for new demo users")

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Sample data is only allowed when DEBUG is True")

        users = []
        for roll, name, email, phone, gender in STUDENTS:
            StudentRecord.objects.update_or_create(
                roll_number=roll,
                defaults={"full_name": name, "email": email, "gender": gender},
            )
            user = User.objects.filter(email=email).first()
            if not user:
                user = User.objects.create_user(
                    email=email, password=options["password"], full_name=name,
                    roll_number=roll, phone=phone, gender=gender, is_verified=True,
                )
            users.append(user)

        asha, ravi, meena, kiran = users

        plan = self.make_plan(asha, "Railway Station", 2, False, "Sample plan 1")
        Participant.objects.get_or_create(plan=plan, user=ravi)
        JoinRequest.objects.get_or_create(plan=plan, requester=ravi, status="ACCEPTED")
        JoinRequest.objects.get_or_create(plan=plan, requester=kiran, status="PENDING")

        self.make_plan(meena, "Airport", 3, True, "Sample plan 2 (female only)")

        self.stdout.write(self.style.SUCCESS("Sample data is ready."))

    def make_plan(self, initiator, destination, days, female_only, label):
        plan = TravelPlan.objects.filter(
            initiator=initiator, description=label,
            status__in=["OPEN", "FULL"], departure_at__gt=timezone.now(),
        ).first()
        if not plan:
            plan = TravelPlan.objects.create(
                initiator=initiator, source="XYZ University", destination=destination,
                pickup_point="Main Gate", departure_at=timezone.now() + timedelta(days=days),
                max_members=4, female_only=female_only, total_fare=1200, description=label,
            )
            Participant.objects.create(plan=plan, user=initiator)
        return plan