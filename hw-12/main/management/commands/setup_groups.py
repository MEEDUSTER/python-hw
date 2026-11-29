from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

# Читачі можуть тільки переглядати книги
READER_PERMS = ["view_book"]

# Бібліотекар може все з книгами, читачами і видачами
LIBRARIAN_PERMS = [
    f"{action}_{model}"
    for model in ["book", "genre", "publisher", "reader", "loan"]
    for action in ["view", "add", "change", "delete"]
]


class Command(BaseCommand):
    help = "Створює групи «Читачі» та «Бібліотекарі» з правами"

    def handle(self, *args, **options):
        for name, codenames in [("Читачі", READER_PERMS), ("Бібліотекарі", LIBRARIAN_PERMS)]:
            group, created = Group.objects.get_or_create(name=name)
            perms = Permission.objects.filter(
                content_type__app_label="main", codename__in=codenames
            )
            group.permissions.set(perms)
            status = "створено" if created else "оновлено"
            self.stdout.write(f"Група «{name}» {status}, прав: {perms.count()}")
