import re

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import PasswordChangeForm

User = get_user_model()


class RegistrationForm(forms.ModelForm):

    password = forms.CharField(
        widget=forms.PasswordInput,
        label='Пароль'
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput,
        label='Повторите пароль'
    )

    class Meta:
        model = User
        fields = ['name', 'surname', 'email', 'password', 'password2']

    def clean(self):

        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password2 = cleaned_data.get('password2')

        if password and password2 and password != password2:
            raise forms.ValidationError('Пароли не совпадают')

        return cleaned_data

    def save(self, commit=True):

        data = self.cleaned_data
        user = User.objects.create_user(
            email=data['email'],
            name=data['name'],
            surname=data['surname'],
            password=data['password'],
        )
        return user


class LoginForm(forms.Form):

    email = forms.EmailField(label='Email')
    password = forms.CharField(
        widget=forms.PasswordInput,
        label='Пароль'
    )


class EditProfileForm(forms.ModelForm):

    class Meta:
        model = User
        fields = ['name', 'surname', 'avatar', 'about', 'phone', 'github_url']

    def __init__(self, *args, **kwargs):

        self.current_user = kwargs.pop('current_user', None)
        super().__init__(*args, **kwargs)

        self.fields['avatar'].required = False

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()

        if not phone:
            return phone

        if not re.match(r'^(\+7|8)\d{10}$', phone):
            raise forms.ValidationError(

            )

        if phone.startswith('8'):
            phone = '+7' + phone[1:]

        users_with_this_phone = User.objects.filter(phone=phone)
        if self.current_user:
            users_with_this_phone = users_with_this_phone.exclude(
                pk=self.current_user.pk)

        if users_with_this_phone.exists():
            raise forms.ValidationError('Этот номер уже зарегистрирован')

        return phone

    def clean_github_url(self):

        url = self.cleaned_data.get('github_url', '').strip()

        if url:
            if not url.startswith(
                    'https://github.com/'
            ) and not url.startswith(
                'http://github.com/'
            ):
                raise forms.ValidationError(
                    'Ссылка должна вести на https://github.com/')

        return url


class ChangePasswordForm(PasswordChangeForm):

    pass
