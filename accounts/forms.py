from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User


# form for new patients, role is not here
class PatientRegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['name', 'email', 'phone']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # add bootstrap style to every box
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'


# Django calls the login field "username", but here it is email
class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'autofocus': True}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password'].widget.attrs['class'] = 'form-control'
