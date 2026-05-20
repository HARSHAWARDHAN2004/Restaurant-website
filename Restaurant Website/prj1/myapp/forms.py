#
from django import forms


class SignupForm(forms.Form):

    username = forms.CharField(max_length=100)

    email = forms.EmailField()

    phone = forms.CharField(max_length=15)

    password = forms.CharField(widget=forms.PasswordInput)

    confirm_password = forms.CharField(widget=forms.PasswordInput)


class LoginFrom(forms.Form):
    username=forms.CharField(max_length=100)
    password=forms.CharField(widget=forms.PasswordInput)    