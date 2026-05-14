import io
import uuid
import random

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.contrib.auth.base_user import BaseUserManager
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

AVATAR_COLORS = ['#2C6FBF', '#7B5EA7',
                 '#27AE87', '#E8704A', '#5D4E99', '#229954']


def generate_avatar(letter):

    bg_color = random.choice(AVATAR_COLORS)
    size = 100

    img = Image.new('RGB', (size, size), color=bg_color)
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype(
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 48)
    except Exception:
        font = ImageFont.load_default()

    char = letter.upper()
    bbox = draw.textbbox((0, 0), char, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size - text_width) / 2
    y = (size - text_height) / 2 - bbox[1]
    draw.text((x, y), char, fill='white', font=font)

    buf = io.BytesIO()
    img.save(buf, 'PNG')
    buf.seek(0)
    return buf.read()


class UserManager(BaseUserManager):

    def create_user(self, email, name, surname, password=None, **extra_fields):
        if not email:
            raise ValueError('Email обязателен')

        email = self.normalize_email(email)
        user = self.model(email=email, name=name,
                          surname=surname, **extra_fields)
        user.set_password(password)

        first_letter = name[0] if name else 'U'
        avatar_bytes = generate_avatar(first_letter)
        filename = f'avatars/avatar_{uuid.uuid4().hex[:8]}.png'
        user.avatar.save(filename, ContentFile(avatar_bytes), save=False)

        user.save(using=self._db)
        return user

    def create_superuser(
            self,
            email,
            name,
            surname,
            password=None,
            **extra_fields):
        extra_fields['is_staff'] = True
        extra_fields['is_superuser'] = True
        return self.create_user(email, name, surname, password, **extra_fields)


class Skill(models.Model):

    name = models.CharField(max_length=124, unique=True,
                            verbose_name='Название навыка')

    class Meta:
        verbose_name = 'Навык'
        verbose_name_plural = 'Навыки'
        ordering = ['name']

    def __str__(self):
        return self.name


class User(AbstractBaseUser, PermissionsMixin):

    email = models.EmailField(unique=True, verbose_name='Email')
    name = models.CharField(max_length=124, verbose_name='Имя')
    surname = models.CharField(max_length=124, verbose_name='Фамилия')
    avatar = models.ImageField(
        upload_to='avatars/', blank=True, verbose_name='Аватар')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    github_url = models.URLField(blank=True, verbose_name='Ссылка на GitHub')
    about = models.TextField(blank=True, max_length=256, verbose_name='О себе')
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    skills = models.ManyToManyField(
        Skill,
        blank=True,
        related_name='users',
        verbose_name='Навыки'
    )

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'surname']

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ['id']

    def __str__(self):
        return f'{self.name} {self.surname} ({self.email})'
