from django.core.management.base import BaseCommand, CommandError

from apps.gitlab.services.synchronization import sync_group_tree


class Command(BaseCommand):
    help = "Synchronize a GitLab group and all descendant groups."

    def add_arguments(self, parser):
        parser.add_argument("--group-id", type=int, default=None)

    def handle(self, *args, **options):
        try:
            summary = sync_group_tree(group_id=options["group_id"])
        except Exception as exc:
            raise CommandError(str(exc)) from exc

        self.stdout.write(self.style.SUCCESS(
            "GitLab synchronization completed: "
            + ", ".join(f"{key}={value}" for key, value in summary.items())
        ))
