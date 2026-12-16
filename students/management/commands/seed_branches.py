from django.core.management.base import BaseCommand

from students.models import Branch

BRANCHES = [
    ('CSE', 'Computer Science & Engineering'),
    ('IT', 'Information Technology'),
    ('ECE', 'Electronics & Communication Engineering'),
    ('ME', 'Mechanical Engineering'),
    ('CE', 'Civil Engineering'),
    ('EE', 'Electrical Engineering'),
]


class Command(BaseCommand):
    help = 'Create the fixed list of branches (safe to run more than once).'

    def handle(self, *args, **options):
        created = 0
        for code, name in BRANCHES:
            _, was_created = Branch.objects.get_or_create(code=code, defaults={'name': name})
            created += was_created
        self.stdout.write(self.style.SUCCESS(
            f'{created} branches created, {len(BRANCHES) - created} already existed.'))