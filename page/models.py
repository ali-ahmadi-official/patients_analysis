from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    LEVEL_CHOICES = [
        ("1", "پرستار"),
        ("2", "کارشناس تغذیه"),
        ("3", "روانشناس"),
        ("4", "پزشک"),
    ]

    level = models.CharField(verbose_name='سطح کاربری', choices=LEVEL_CHOICES, null=True, blank=True)

    class Meta:
        verbose_name = 'کاربر'
        verbose_name_plural = 'کاربران'

    def __str__(self):
        return self.username