from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models

from .managers import UserManager

# phone must be 10 digits and start with 9
phone_check = RegexValidator(
    r'^9[0-9]{9}$', 'Phone must be 10 digits and start with 9.'
)


class User(AbstractUser):
    ROLES = [
        ('patient', 'Patient'),
        ('doctor', 'Doctor'),
        ('admin', 'Admin'),
    ]

    # remove these, we use email and name
    username = None
    first_name = None
    last_name = None

    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=10, validators=[phone_check])
    role = models.CharField(max_length=10, choices=ROLES, default='patient')

    USERNAME_FIELD = 'email'  # login with email
    REQUIRED_FIELDS = ['name', 'phone']  # createsuperuser asks these

    objects = UserManager()

    # forms call this before checking if email is unique
    def clean(self):
        super().clean()
        self.email = self.email.lower()

    # only role admin can open the admin site
    def save(self, *args, **kwargs):
        self.is_staff = self.role == 'admin'
        super().save(*args, **kwargs)

    def get_full_name(self):
        return self.name

    def get_short_name(self):
        return self.name

    def __str__(self):
        return self.email
