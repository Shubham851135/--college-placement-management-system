from django.conf import settings
from django.db import models


class Application(models.Model):
    class Status(models.TextChoices):
        APPLIED = 'applied', 'Applied'
        SHORTLISTED = 'shortlisted', 'Shortlisted'
        ASSESSMENT = 'assessment_completed', 'Assessment Completed'
        INTERVIEW = 'interview_scheduled', 'Interview Scheduled'
        SELECTED = 'selected', 'Selected'
        REJECTED = 'rejected', 'Rejected'
        WITHDRAWN = 'withdrawn', 'Withdrawn'

    WITHDRAWABLE_STATUSES = (Status.APPLIED, Status.SHORTLISTED,
                             Status.ASSESSMENT, Status.INTERVIEW)

    student = models.ForeignKey('students.StudentProfile', on_delete=models.CASCADE,
                                related_name='applications')
    drive = models.ForeignKey('companies.PlacementDrive', on_delete=models.PROTECT,
                              related_name='applications')
    applied_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=30, choices=Status.choices, default=Status.APPLIED)
    is_eligible = models.BooleanField(default=True)

    class Meta:
        ordering = ['-applied_at']
        constraints = [
            models.UniqueConstraint(fields=['student', 'drive'],
                                    name='unique_application_per_drive')]
        indexes = [models.Index(fields=['status'])]

    def __str__(self):
        return f'{self.student.name} -> {self.drive}'

    @property
    def can_withdraw(self):
        return self.status in self.WITHDRAWABLE_STATUSES


class RoundResult(models.Model):
    class Result(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CLEARED = 'cleared', 'Cleared'
        FAILED = 'failed', 'Failed'

    application = models.ForeignKey(Application, on_delete=models.CASCADE,
                                    related_name='round_results')
    round = models.ForeignKey('companies.InterviewRound', on_delete=models.CASCADE,
                              related_name='results')
    result = models.CharField(max_length=10, choices=Result.choices, default=Result.PENDING)
    remarks = models.CharField(max_length=200, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['application', 'round'],
                                    name='unique_result_per_round')]

    def __str__(self):
        return f'{self.application} - {self.round.name}: {self.result}'


class SelectionRecord(models.Model):
    class Decision(models.TextChoices):
        SELECTED = 'selected', 'Selected'
        REJECTED = 'rejected', 'Rejected'
        WAITING = 'waiting', 'Waiting'

    application = models.OneToOneField(Application, on_delete=models.CASCADE,
                                       related_name='selection')
    status = models.CharField(max_length=10, choices=Decision.choices)
    ctc_offered = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    decided_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                   null=True, blank=True, related_name='+')
    decided_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'{self.application}: {self.status}'
