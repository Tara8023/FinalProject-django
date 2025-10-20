from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator  # ← اضافه شد

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'ادمین'),
        ('teacher', 'استاد'),
        ('student', 'دانشجو'),
    )

    full_name = models.CharField('نام و نام‌خانوادگی', max_length=150, blank=True)
    role = models.CharField('نقش', max_length=10, choices=ROLE_CHOICES, default='student')

    def __str__(self):
        name = self.full_name or self.username
        return f"{name} - {self.get_role_display()}"


class Challenge(models.Model):
    title = models.CharField('عنوان', max_length=255)
    description = models.TextField('توضیحات', blank=True)
    category = models.CharField('دسته‌بندی', max_length=100, blank=True, null=True)
    start_date = models.DateField('تاریخ شروع')
    end_date = models.DateField('تاریخ پایان')
    created_at = models.DateTimeField('تاریخ ایجاد', auto_now_add=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='challenges_created',
        verbose_name='ایجادکننده',
    )

    class Meta:
        ordering = ('-created_at',)
        verbose_name = 'چالش'
        verbose_name_plural = 'چالش‌ها'

    def __str__(self):
        return self.title


class Participation(models.Model):
    STATUS_CHOICES = [
        ('pending', 'در انتظار بررسی'),
        ('approved', 'تأیید شده'),
        ('rejected', 'رد شده'),
        ('in_progress', 'در حال انجام'),
    ]

    challenge = models.ForeignKey(
        Challenge,
        on_delete=models.CASCADE,
        related_name='participations',
        verbose_name='چالش',
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='participations',
        verbose_name='دانشجو',
    )

    status = models.CharField('وضعیت', max_length=20, choices=STATUS_CHOICES, default='in_progress')
    progress_report = models.TextField('گزارش پیشرفت', blank=True, null=True)
    submission_file = models.FileField('فایل ارسال', upload_to='submissions/', blank=True, null=True)
    submitted_at = models.DateTimeField('زمان ثبت‌نام', auto_now_add=True)


    grade = models.PositiveSmallIntegerField('نمره', blank=True, null=True,
                                             validators=[MinValueValidator(0), MaxValueValidator(20)])
    feedback = models.TextField('بازخورد', blank=True, null=True)

    class Meta:
        ordering = ('-submitted_at',)
        constraints = [
            models.UniqueConstraint(fields=['challenge', 'student'], name='unique_participation_per_student')
        ]
        verbose_name = 'مشارکت'
        verbose_name_plural = 'مشارکت‌ها'

    def __str__(self):
        return f"{self.student.username} - {self.challenge.title}"
