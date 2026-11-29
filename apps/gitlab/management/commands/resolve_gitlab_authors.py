from django.core.management.base import BaseCommand

from apps.gitlab.services.commit_ingestion import apply_author_identity_mappings


class Command(BaseCommand):
    help = "Apply staff-verified author identity mappings to previously ingested commits."

    def handle(self, *args, **options):
        updated = apply_author_identity_mappings()
        self.stdout.write(self.style.SUCCESS(f"Resolved {updated} existing commit identities."))
