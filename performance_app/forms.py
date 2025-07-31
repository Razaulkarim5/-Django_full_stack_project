from django import forms
from django.contrib.auth.forms import (
    UserCreationForm, AuthenticationForm,
    PasswordResetForm, SetPasswordForm,
    PasswordChangeForm
)
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from .models import UserProfile  # ✅ Required to save raw_password

# ✅ Custom signup form that also stores raw password
class CustomSignupForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(required=False)
    last_name = forms.CharField(required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit)
        raw_password = self.cleaned_data.get("password1")
        UserProfile.objects.create(user=user, raw_password=raw_password)
        return user


class CustomLoginForm(forms.Form):
    username_or_email = forms.CharField(label="Username or Email")
    password = forms.CharField(widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)
        self.user = None

    def clean(self):
        cleaned_data = super().clean()
        username_or_email = cleaned_data.get('username_or_email')
        password = cleaned_data.get('password')

        if username_or_email and password:
            try:
                user = User.objects.get(email=username_or_email)
                username = user.username
            except User.DoesNotExist:
                username = username_or_email

            self.user = authenticate(request=self.request, username=username, password=password)
            if self.user is None:
                raise forms.ValidationError("Invalid username/email or password.")

        return cleaned_data

    def get_user(self):
        return self.user


class CustomPasswordResetForm(PasswordResetForm):
    email_template_name = 'registration/password_reset_email.html'

    def get_users(self, email):
        return User._default_manager.filter(email__iexact=email, is_active=True)


class CustomPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(label="Old Password", widget=forms.PasswordInput)
    new_password1 = forms.CharField(label="New Password", widget=forms.PasswordInput)
    new_password2 = forms.CharField(label="Confirm New Password", widget=forms.PasswordInput)


class CustomSetPasswordForm(SetPasswordForm):
    new_password1 = forms.CharField(label="New password", widget=forms.PasswordInput)
    new_password2 = forms.CharField(label="Confirm new password", widget=forms.PasswordInput)


class LogoutForm(forms.Form):
    """A simple form to use for logging out with CSRF protection."""
    pass
