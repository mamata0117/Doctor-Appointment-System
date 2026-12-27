import getpass
import msvcrt  # reads keys, only on Windows

from django.contrib.auth.management.commands.createsuperuser import (
    Command as DjangoCommand,
)


# ask password and show * for each letter
def star_password(prompt='Password: '):
    print(prompt, end='', flush=True)
    password = ''
    while True:
        key = msvcrt.getwch()
        if key == '\r':  # Enter
            print()
            return password
        elif key == '\x03':  # Ctrl+C
            raise KeyboardInterrupt
        elif key == '\b':  # Backspace
            if password:
                password = password[:-1]
                print('\b \b', end='', flush=True)  # remove one *
        elif key in '\x00\xe0':  # arrow and F keys send 2 codes, skip both
            msvcrt.getwch()
        elif key.isprintable():
            password += key
            print('*', end='', flush=True)


class Command(DjangoCommand):
    def handle(self, *args, **options):
        old = getpass.getpass
        getpass.getpass = star_password  # Django will use our function
        try:
            return super().handle(*args, **options)
        finally:
            getpass.getpass = old  # put the old one back
