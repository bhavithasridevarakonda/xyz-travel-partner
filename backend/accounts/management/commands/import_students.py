import csv

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import StudentRecord

COLUMNS = ["roll_number", "full_name", "email", "gender"]


class Command(BaseCommand):
    help = "Import the student list from a CSV file"

    def add_arguments(self, parser):
        parser.add_argument("csv_path")

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            with open(options["csv_path"], newline="", encoding="utf-8-sig") as file:
                reader = csv.DictReader(file)
                if not set(COLUMNS).issubset(reader.fieldnames or []):
                    raise CommandError(f"CSV needs these columns: {', '.join(COLUMNS)}")
                rows = list(reader)
        except FileNotFoundError:
            raise CommandError("CSV file not found")

        for number, row in enumerate(rows, start=2):
            data = {column: (row[column] or "").strip() for column in COLUMNS}
            data["roll_number"] = data["roll_number"].upper()
            data["email"] = data["email"].lower()
            data["gender"] = data["gender"].upper()

            record = StudentRecord.objects.filter(roll_number=data["roll_number"]).first()
            record = record or StudentRecord()
            for column, value in data.items():
                setattr(record, column, value)

            try:
                record.full_clean()
            except ValidationError as error:
                raise CommandError(f"Line {number}: {error.message_dict}. Nothing was imported.")
            record.save()

        self.stdout.write(self.style.SUCCESS(f"Imported {len(rows)} student record(s)."))