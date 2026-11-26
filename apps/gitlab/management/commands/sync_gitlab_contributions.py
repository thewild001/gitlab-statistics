from django.core.management.base import BaseCommand, CommandError

from apps.gitlab.services.commit_ingestion import sync_group_contributions


class Command(BaseCommand):
    help = "Ingest normalized commit metadata for projects in the configured GitLab group."

    def add_arguments(self, parser):
        parser.add_argument("--group-id", type=int, default=None)

    def handle(self, *args, **options):
        try:
            summary = sync_group_contributions(group_id=options["group_id"])
        except Exception as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(self.style.SUCCESS(
            "GitLab contribution ingestion completed: "
            + ", ".join(f"{key}={value}" for key, value in summary.items())
        ))
