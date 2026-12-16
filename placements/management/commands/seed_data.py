"""Fill the database with realistic sample data so the dashboard and reports have something to show.

    python manage.py seed_data            create sample students, companies, drives, applications
    python manage.py seed_data --clear    remove everything this command created

Development only (refuses to run when DEBUG=False). Sample students log in with
student01@sample.test ... student60@sample.test and the password printed at the end.
"""
import random
from datetime import datetime, time, timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from companies.models import Company, InterviewRound, PlacementDrive
from placements.models import Application, RoundResult, SelectionRecord
from placements.services import check_eligibility
from students.models import Branch, MasterStudent, StudentProfile

SAMPLE_DOMAIN = '@sample.test'
SAMPLE_PASSWORD = 'Student@12345'
SAMPLE_SUFFIX = ' (Sample)'
ENROLLMENT_PREFIX = 'SMP'

FIRST = ['Aarav', 'Vivaan', 'Aditya', 'Arjun', 'Rohan', 'Karan', 'Ishaan', 'Rahul', 'Ananya',
         'Diya', 'Priya', 'Riya', 'Sneha', 'Neha', 'Pooja', 'Kavya', 'Meera', 'Isha', 'Nisha',
         'Simran']
LAST = ['Sharma', 'Verma', 'Gupta', 'Singh', 'Mehta', 'Jain', 'Agarwal', 'Yadav', 'Meena',
        'Saxena', 'Joshi', 'Chauhan', 'Rathore', 'Bansal', 'Khandelwal']
BRANCH_WEIGHTS = [('CSE', 4), ('IT', 3), ('ECE', 3), ('ME', 2), ('CE', 1), ('EE', 2)]

# name, role, location, ctc (LPA), min cgpa, branches, batch, days from today (negative = past)
DRIVES = [
    ('TCS', 'Systems Engineer', 'Jaipur', '7.00', '6.0', ['CSE', 'IT', 'ECE', 'EE'], 2027, -40),
    ('Infosys', 'Software Developer', 'Pune', '6.50', '6.0', ['CSE', 'IT', 'ECE'], 2027, -25),
    ('Wipro', 'Project Engineer', 'Bengaluru', '5.50', '5.5', ['CSE', 'IT', 'ECE', 'ME', 'EE'], 2027, -10),
    ('Accenture', 'Associate Engineer', 'Gurugram', '8.00', '7.0', ['CSE', 'IT'], 2027, 12),
    ('Cognizant', 'Programmer Analyst', 'Chennai', '6.00', '6.0', ['CSE', 'IT', 'ECE', 'EE'], 2027, 20),
    ('Capgemini', 'Analyst', 'Mumbai', '9.50', '7.5', ['CSE', 'IT', 'ECE'], 2027, 30),
    ('L&T Construction', 'Graduate Engineer Trainee', 'Hyderabad', '5.00', '6.0', ['CE', 'ME', 'EE'], 2027, -55),
    ('HCL', 'Graduate Engineer', 'Noida', '5.20', '6.0', ['CSE', 'IT', 'ECE', 'ME'], 2026, -150),
    ('Tech Mahindra', 'Software Engineer', 'Jaipur', '6.20', '6.0', ['CSE', 'IT', 'ECE', 'EE'], 2026, -120),
]
ROUND_NAMES = ['Aptitude Test', 'Technical Interview', 'HR Interview']


class Command(BaseCommand):
    help = 'Create (or with --clear remove) sample data for demos and testing.'

    def add_arguments(self, parser):
        parser.add_argument('--clear', action='store_true',
                            help='Remove the sample data created by this command.')

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError('seed_data is for development only (DEBUG must be True).')
        if options['clear']:
            self._clear()
            self.stdout.write(self.style.SUCCESS('Sample data removed.'))
            return
        if User.objects.filter(email__endswith=SAMPLE_DOMAIN).exists():
            raise CommandError('Sample data already exists. Run "seed_data --clear" first.')

        call_command('seed_branches', verbosity=0)
        rng = random.Random(42)
        with transaction.atomic():
            students = self._create_students(rng)
            drives = self._create_drives()
            created, selected = self._create_applications(rng, students, drives)

        self.stdout.write(self.style.SUCCESS(
            f'Created {len(students)} students, {len(drives)} drives, '
            f'{created} applications, {selected} selections.'))
        self.stdout.write(f'Sample student logins: student01{SAMPLE_DOMAIN} ... '
                          f'student{len(students):02d}{SAMPLE_DOMAIN}')
        self.stdout.write(f'Password for all sample students: {SAMPLE_PASSWORD}')

    # ------------------------------------------------------------------
    def _clear(self):
        User.objects.filter(email__endswith=SAMPLE_DOMAIN).delete()  # cascades to profiles, applications
        MasterStudent.objects.filter(enrollment_no__startswith=ENROLLMENT_PREFIX).delete()
        PlacementDrive.objects.filter(company__name__endswith=SAMPLE_SUFFIX).delete()
        Company.objects.filter(name__endswith=SAMPLE_SUFFIX).delete()

    def _create_students(self, rng):
        branches = {b.code: b for b in Branch.objects.all()}
        pool = [code for code, weight in BRANCH_WEIGHTS for _ in range(weight)]
        hashed_password = make_password(SAMPLE_PASSWORD)  # hash once, reuse for every sample user
        students = []
        # 45 students of the 2027 batch, 15 of the 2026 batch
        plan = [(2027, 45), (2026, 15)]
        index = 0
        for year, count in plan:
            for _ in range(count):
                index += 1
                name = f'{rng.choice(FIRST)} {rng.choice(LAST)}'
                branch = branches[rng.choice(pool)]
                enrollment = f'{ENROLLMENT_PREFIX}{year % 100}{index:03d}'
                MasterStudent.objects.create(
                    enrollment_no=enrollment, name=name, branch=branch, graduation_year=year)
                user = User.objects.create(
                    email=f'student{index:02d}{SAMPLE_DOMAIN}', password=hashed_password,
                    role='student')
                profile = StudentProfile.objects.create(
                    user=user, name=name, phone=f'9{rng.randint(100000000, 999999999)}',
                    enrollment_no=enrollment, branch=branch, semester=8 if year == 2026 else 7,
                    cgpa=Decimal(str(round(rng.uniform(5.5, 9.6), 2))), graduation_year=year)
                students.append(profile)
        return students

    def _create_drives(self):
        today = timezone.localdate()
        branches = {b.code: b for b in Branch.objects.all()}
        drives = []
        for name, role, location, ctc, cgpa, codes, year, offset in DRIVES:
            company = Company.objects.create(
                name=name + SAMPLE_SUFFIX,
                description=f'{name} is a leading employer that recruits engineering graduates '
                            'through campus placement drives.',
                website='https://www.example.com')
            drive_date = today + timedelta(days=offset)
            drive = PlacementDrive.objects.create(
                company=company, job_role=role, location=location, ctc=Decimal(ctc),
                min_cgpa=Decimal(cgpa), graduation_year=year, drive_date=drive_date,
                deadline=drive_date - timedelta(days=3), vacancies=20,
                required_skills='Problem solving, communication, programming fundamentals',
                selection_process='Aptitude test, technical interview and HR interview.')
            drive.eligible_branches.set([branches[c] for c in codes])
            for round_name in ROUND_NAMES:
                InterviewRound.objects.create(drive=drive, name=round_name)
            drives.append(drive)
        return drives

    def _aware(self, day, rng):
        moment = datetime.combine(day, time(hour=rng.randint(9, 18), minute=rng.randint(0, 59)))
        return min(timezone.make_aware(moment), timezone.now())

    def _create_applications(self, rng, students, drives):
        today = timezone.localdate()
        created = selected_count = 0
        for drive in drives:
            drive = PlacementDrive.objects.prefetch_related('eligible_branches', 'rounds').get(pk=drive.pk)
            rounds = list(drive.rounds.all())
            is_past = drive.drive_date < today
            for student in students:
                eligible, _ = check_eligibility(student, drive, None)
                if not eligible or rng.random() > 0.7:
                    continue
                if is_past:
                    status = rng.choices(
                        [Application.Status.SELECTED, Application.Status.REJECTED,
                         Application.Status.INTERVIEW, Application.Status.SHORTLISTED],
                        weights=[22, 45, 13, 20])[0]
                else:
                    status = rng.choices(
                        [Application.Status.APPLIED, Application.Status.SHORTLISTED],
                        weights=[75, 25])[0]
                application = Application.objects.create(student=student, drive=drive, status=status)
                created += 1

                applied_day = drive.deadline - timedelta(days=rng.randint(0, 14))
                Application.objects.filter(pk=application.pk).update(
                    applied_at=self._aware(applied_day, rng))

                cleared = {Application.Status.SELECTED: 3, Application.Status.REJECTED: rng.randint(0, 2),
                           Application.Status.INTERVIEW: 2, Application.Status.SHORTLISTED: 1}.get(status, 0)
                for position, round_ in enumerate(rounds):
                    if position < cleared:
                        result = RoundResult.Result.CLEARED
                    elif position == cleared and status == Application.Status.REJECTED:
                        result = RoundResult.Result.FAILED
                    else:
                        continue
                    RoundResult.objects.create(application=application, round=round_, result=result)

                if status in (Application.Status.SELECTED, Application.Status.REJECTED):
                    decision = (SelectionRecord.Decision.SELECTED if status == Application.Status.SELECTED
                                else SelectionRecord.Decision.REJECTED)
                    record = SelectionRecord.objects.create(
                        application=application, status=decision,
                        ctc_offered=drive.ctc if decision == SelectionRecord.Decision.SELECTED else None)
                    decided_day = min(drive.drive_date + timedelta(days=rng.randint(0, 6)), today)
                    SelectionRecord.objects.filter(pk=record.pk).update(
                        decided_at=self._aware(decided_day, rng))
                    if decision == SelectionRecord.Decision.SELECTED:
                        selected_count += 1
        return created, selected_count
