from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Max
from django.utils import timezone


class Company(models.Model):
    name = models.CharField(max_length=150, unique=True)
    description = models.TextField()
    website = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'companies'

    def __str__(self):
        return self.name


class PlacementDrive(models.Model):
    company = models.ForeignKey(Company, on_delete=models.PROTECT, related_name='drives')
    job_role = models.CharField(max_length=150)
    location = models.CharField(max_length=150)
    ctc = models.DecimalField(
        max_digits=6, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))],
        help_text='Package in LPA')
    required_skills = models.TextField(blank=True)
    min_cgpa = models.DecimalField(
        max_digits=4, decimal_places=2, default=Decimal('0'),
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('10'))])
    eligible_branches = models.ManyToManyField('students.Branch', related_name='drives')
    graduation_year = models.PositiveSmallIntegerField()
    drive_date = models.DateField()
    deadline = models.DateField(help_text='Last date to apply')
    selection_process = models.TextField(blank=True)
    vacancies = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                   null=True, blank=True, related_name='created_drives')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-drive_date']
        indexes = [models.Index(fields=['deadline']), models.Index(fields=['drive_date'])]

    def __str__(self):
        return f'{self.company.name} - {self.job_role}'

    @property
    def is_open(self):
        return self.deadline >= timezone.localdate()


class InterviewRound(models.Model):
    drive = models.ForeignKey(PlacementDrive, on_delete=models.CASCADE, related_name='rounds')
    name = models.CharField(max_length=100)
    order = models.PositiveSmallIntegerField(blank=True, null=True, editable=False)
    date = models.DateField(blank=True, null=True)

    class Meta:
        ordering = ['order']
        constraints = [
            models.UniqueConstraint(fields=['drive', 'order'], name='unique_round_order_per_drive')]

    def __str__(self):
        return f'{self.drive} - {self.name}'

    def save(self, *args, **kwargs):
        if self.order is None:
            last = InterviewRound.objects.filter(drive=self.drive).aggregate(m=Max('order'))['m']
            self.order = (last or 0) + 1
        super().save(*args, **kwargs)