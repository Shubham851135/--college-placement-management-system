from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from companies.models import Company, InterviewRound, PlacementDrive
from dashboard.stats import get_dashboard_stats
from placements.models import Application, RoundResult, SelectionRecord
from placements.services import apply_to_drive, best_offer, check_eligibility
from students.models import Branch, StudentProfile


def make_student(email, branch, cgpa='8.00', year=2027, enrollment=None):
    user = User.objects.create_user(email, 'Pass12345!x', role='student')
    return StudentProfile.objects.create(
        user=user, name=email.split('@')[0].title(), phone='9876543210',
        enrollment_no=enrollment or email.split('@')[0].upper(), branch=branch,
        semester=7, cgpa=Decimal(cgpa), graduation_year=year)


def make_drive(company, ctc, branches, min_cgpa='6.00', year=2027, days_left=10):
    today = timezone.localdate()
    drive = PlacementDrive.objects.create(
        company=company, job_role='Engineer', location='Jaipur', ctc=Decimal(ctc),
        min_cgpa=Decimal(min_cgpa), graduation_year=year,
        drive_date=today + timedelta(days=days_left + 5),
        deadline=today + timedelta(days=days_left), vacancies=5)
    drive.eligible_branches.set(branches)
    return drive


def select(application, ctc=None):
    application.status = Application.Status.SELECTED
    application.save()
    SelectionRecord.objects.create(
        application=application, status=SelectionRecord.Decision.SELECTED,
        ctc_offered=Decimal(ctc) if ctc else None)


class BaseCase(TestCase):
    def setUp(self):
        self.cse = Branch.objects.create(code='CSE', name='Computer Science')
        self.me = Branch.objects.create(code='ME', name='Mechanical')
        self.alpha = Company.objects.create(name='Alpha', description='d')
        self.beta = Company.objects.create(name='Beta', description='d')
        self.gamma = Company.objects.create(name='Gamma', description='d')
        self.student = make_student('asha@test.com', self.cse)
        self.tpo = User.objects.create_user('tpo@test.com', 'Pass12345!x', role='tpo')


class EligibilityTests(BaseCase):
    def test_eligible_student(self):
        drive = make_drive(self.alpha, '7', [self.cse])
        ok, reasons = check_eligibility(self.student, drive, None)
        self.assertTrue(ok)
        self.assertEqual(reasons, [])

    def test_low_cgpa_is_not_eligible(self):
        drive = make_drive(self.alpha, '7', [self.cse], min_cgpa='9.00')
        ok, reasons = check_eligibility(self.student, drive, None)
        self.assertFalse(ok)
        self.assertIn('CGPA', reasons[0])

    def test_wrong_branch_is_not_eligible(self):
        drive = make_drive(self.alpha, '7', [self.me])
        self.assertFalse(check_eligibility(self.student, drive, None)[0])

    def test_wrong_batch_is_not_eligible(self):
        drive = make_drive(self.alpha, '7', [self.cse], year=2028)
        self.assertFalse(check_eligibility(self.student, drive, None)[0])


class ApplicationRuleTests(BaseCase):
    def test_apply_then_duplicate_is_blocked(self):
        drive = make_drive(self.alpha, '7', [self.cse])
        ok, _ = apply_to_drive(self.student, drive)
        self.assertTrue(ok)
        ok, message = apply_to_drive(self.student, drive)
        self.assertFalse(ok)
        self.assertIn('already applied', message)
        self.assertEqual(Application.objects.count(), 1)

    def test_withdrawn_application_still_blocks_reapply(self):
        drive = make_drive(self.alpha, '7', [self.cse])
        apply_to_drive(self.student, drive)
        Application.objects.update(status=Application.Status.WITHDRAWN)
        self.assertFalse(apply_to_drive(self.student, drive)[0])

    def test_deadline_passed(self):
        drive = make_drive(self.alpha, '7', [self.cse], days_left=-1)
        ok, message = apply_to_drive(self.student, drive)
        self.assertFalse(ok)
        self.assertIn('deadline', message)

    def test_ineligible_student_cannot_apply(self):
        drive = make_drive(self.alpha, '7', [self.me])
        self.assertFalse(apply_to_drive(self.student, drive)[0])
        self.assertEqual(Application.objects.count(), 0)

    def test_placed_student_needs_a_higher_ctc(self):
        first = make_drive(self.alpha, '7', [self.cse])
        apply_to_drive(self.student, first)
        select(Application.objects.get(), ctc='7')
        self.assertEqual(best_offer(self.student), Decimal('7.00'))

        lower = make_drive(self.beta, '5', [self.cse])
        equal = make_drive(self.beta, '7', [self.cse])
        higher = make_drive(self.gamma, '9', [self.cse])
        self.assertFalse(apply_to_drive(self.student, lower)[0])
        self.assertFalse(apply_to_drive(self.student, equal)[0])
        self.assertTrue(apply_to_drive(self.student, higher)[0])

    def test_best_offer_uses_ctc_offered_by_tpo(self):
        drive = make_drive(self.alpha, '7', [self.cse])
        apply_to_drive(self.student, drive)
        select(Application.objects.get(), ctc='8.5')
        self.assertEqual(best_offer(self.student), Decimal('8.50'))


class StatsTests(BaseCase):
    def test_student_selected_by_two_companies_counts_once(self):
        other = make_student('ravi@test.com', self.cse)
        d1 = make_drive(self.alpha, '7', [self.cse])
        d2 = make_drive(self.beta, '9', [self.cse])
        for drive in (d1, d2):
            apply_to_drive(self.student, drive)
        apply_to_drive(other, d1)
        for application in Application.objects.filter(student=self.student):
            select(application)

        cards = get_dashboard_stats()['cards']
        self.assertEqual(cards['total_students'], 2)
        self.assertEqual(cards['placed_students'], 1)      # counted once
        self.assertEqual(cards['unplaced_students'], 1)
        self.assertEqual(cards['eligible_students'], 2)
        self.assertEqual(cards['placement_percentage'], 50.0)
        self.assertEqual(cards['participating_students'], 2)
        self.assertEqual(cards['total_drives'], 2)
        self.assertEqual(cards['companies_visited'], 2)

    def test_empty_database_has_zero_percentage(self):
        StudentProfile.objects.all().delete()
        self.assertEqual(get_dashboard_stats()['cards']['placement_percentage'], 0)

    def test_withdrawn_students_are_not_participating(self):
        drive = make_drive(self.alpha, '7', [self.cse])
        apply_to_drive(self.student, drive)
        Application.objects.update(status=Application.Status.WITHDRAWN)
        self.assertEqual(get_dashboard_stats()['cards']['participating_students'], 0)


class AccessControlTests(BaseCase):
    def test_anonymous_users_are_sent_to_login(self):
        for name in ('dashboard:tpo_home', 'students:home', 'placements:drive_list',
                     'tpostudents:list', 'reports:index'):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302, name)
            self.assertIn('/login/', response['Location'])

    def test_student_cannot_open_tpo_pages(self):
        self.client.force_login(self.student.user)
        for name in ('dashboard:tpo_home', 'dashboard:chart_data', 'tpostudents:list',
                     'companies:list', 'drives:list', 'masterlist:list', 'reports:index',
                     'staff:list'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 403, name)

    def test_tpo_cannot_open_student_pages(self):
        self.client.force_login(self.tpo)
        for name in ('students:profile', 'placements:drive_list', 'placements:my_applications'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 403, name)

    def test_student_cannot_see_another_students_application(self):
        drive = make_drive(self.alpha, '7', [self.cse])
        other = make_student('ravi@test.com', self.cse)
        apply_to_drive(other, drive)
        application = Application.objects.get()
        self.client.force_login(self.student.user)
        self.assertEqual(
            self.client.get(reverse('placements:application_detail', args=[application.pk])).status_code, 404)
        response = self.client.post(reverse('placements:application_withdraw', args=[application.pk]))
        self.assertEqual(response.status_code, 404)

    def test_student_cannot_change_application_status(self):
        drive = make_drive(self.alpha, '7', [self.cse])
        apply_to_drive(self.student, drive)
        application = Application.objects.get()
        self.client.force_login(self.student.user)
        response = self.client.post(reverse('tpoapps:detail', args=[application.pk]),
                                    {'action': 'status', 'status': 'selected'})
        self.assertEqual(response.status_code, 403)
        application.refresh_from_db()
        self.assertEqual(application.status, Application.Status.APPLIED)

    def test_inactive_account_cannot_log_in(self):
        self.student.user.is_active = False
        self.student.user.save()
        response = self.client.post(reverse('accounts:login'),
                                    {'username': 'asha@test.com', 'password': 'Pass12345!x'})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)


class TpoWorkflowTests(BaseCase):
    def setUp(self):
        super().setUp()
        self.drive = make_drive(self.alpha, '7', [self.cse])
        for name in ('Aptitude', 'Technical'):
            InterviewRound.objects.create(drive=self.drive, name=name)
        apply_to_drive(self.student, self.drive)
        self.application = Application.objects.get()
        self.url = reverse('tpoapps:detail', args=[self.application.pk])
        self.client.force_login(self.tpo)

    def test_status_update(self):
        self.client.post(self.url, {'action': 'status', 'status': 'shortlisted'})
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, 'shortlisted')

    def test_round_results_saved(self):
        rounds = list(self.drive.rounds.all())
        data = {'action': 'rounds'}
        for r in rounds:
            data[f'result_{r.id}'] = 'cleared'
            data[f'remarks_{r.id}'] = 'Good'
        self.client.post(self.url, data)
        self.assertEqual(RoundResult.objects.filter(result='cleared').count(), 2)

    def test_selecting_marks_student_placed_and_reopening_removes_decision(self):
        self.client.post(self.url, {'action': 'decision', 'decision': 'selected', 'ctc_offered': '7.5'})
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, 'selected')
        self.assertEqual(best_offer(self.student), Decimal('7.50'))

        self.client.post(self.url, {'action': 'status', 'status': 'interview_scheduled'})
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, 'interview_scheduled')
        self.assertFalse(SelectionRecord.objects.exists())
        self.assertIsNone(best_offer(self.student))

    def test_waiting_keeps_student_unplaced(self):
        self.client.post(self.url, {'action': 'decision', 'decision': 'waiting'})
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, 'applied')
        self.assertIsNone(best_offer(self.student))

    def test_withdrawn_application_is_locked(self):
        Application.objects.update(status=Application.Status.WITHDRAWN)
        self.client.post(self.url, {'action': 'decision', 'decision': 'selected'})
        self.application.refresh_from_db()
        self.assertEqual(self.application.status, 'withdrawn')

    def test_selection_sends_email_and_logs_it(self):
        from django.core import mail
        self.client.post(self.url, {'action': 'decision', 'decision': 'selected'})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn('selected', mail.outbox[0].body.lower())
