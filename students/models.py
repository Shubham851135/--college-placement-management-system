from decimal import Decimal

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models

phone_validator = RegexValidator(r'^[6-9]\d{9}$', 'Enter a valid 10-digit mobile number.')

SEMESTER_CHOICES = [(i, f'Semester {i}') for i in range(1, 9)]


class Branch(models.Model):
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)

    class Meta:
        ordering = ['code']
        verbose_name_plural = 'branches'

    def __str__(self):
        return self.code


class MasterStudent(models.Model):
    """Official college records. Registration is allowed only if a student matches one of these."""
    enrollment_no = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=100)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='master_students')
    graduation_year = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ['enrollment_no']
        indexes = [models.Index(fields=['graduation_year'])]

    def __str__(self):
        return f'{self.enrollment_no} - {self.name}'


class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='student_profile')
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=10, validators=[phone_validator])
    enrollment_no = models.CharField(max_length=30, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='students')
    semester = models.PositiveSmallIntegerField(choices=SEMESTER_CHOICES)
    cgpa = models.DecimalField(
        max_digits=4, decimal_places=2,
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('10'))])
    graduation_year = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        indexes = [models.Index(fields=['graduation_year'])]

    def __str__(self):
        return f'{self.name} ({self.enrollment_no})'