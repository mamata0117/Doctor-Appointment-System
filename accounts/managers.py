from django.contrib.auth.models import BaseUserManager


class UserManager(BaseUserManager):

    # make a normal user
    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError('Email is required')
        user = self.model(email=email.lower(), **extra)
        user.set_password(password)  # save password as hash
        user.save(using=self._db)
        return user

    # used by the createsuperuser command
    def create_superuser(self, email, password=None, **extra):
        extra['role'] = 'admin'
        extra['is_superuser'] = True
        return self.create_user(email, password, **extra)

    # find user by email at login, small or capital letters both work
    def get_by_natural_key(self, email):
        return self.get(email=email.lower())
