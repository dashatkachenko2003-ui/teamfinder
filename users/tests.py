from http import HTTPStatus
from django.test import TestCase
from django.urls import reverse
from users.models import User


class AuthenticationTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email='alice@example.com',
            password='secret_pass_42',
            name='Alice',
            surname='Smith',
        )

    def test_login_page_status(self):
        resp = self.client.get(reverse('users:login'))
        self.assertEqual(resp.status_code, HTTPStatus.OK)

    def test_register_page_status(self):
        resp = self.client.get(reverse('users:register'))
        self.assertEqual(resp.status_code, HTTPStatus.OK)

    def test_successful_login_redirects(self):
        resp = self.client.post(reverse('users:login'), {
            'email': 'alice@example.com',
            'password': 'secret_pass_42',
        })
        self.assertRedirects(resp, reverse('projects:project_list'))

    def test_wrong_credentials_stays_on_login(self):
        resp = self.client.post(reverse('users:login'), {
            'email': 'alice@example.com',
            'password': 'wrong_password',
        })
        self.assertEqual(resp.status_code, HTTPStatus.OK)

    def test_user_profile_page(self):
        resp = self.client.get(
            reverse('users:user_detail', kwargs={'pk': self.user.pk})
        )
        self.assertEqual(resp.status_code, HTTPStatus.OK)

    def test_edit_profile_requires_auth(self):
        resp = self.client.get(reverse('users:edit_profile'))
        self.assertRedirects(
            resp,
            f"{reverse('users:login')}?next={reverse('users:edit_profile')}"
        )

    def test_register_new_user(self):
        resp = self.client.post(reverse('users:register'), {
            'name': 'Bob',
            'surname': 'Jones',
            'email': 'bob@example.com',
            'password': 'testpass99',
            'password2': 'testpass99',
        })
        self.assertRedirects(resp, reverse('projects:project_list'))
        self.assertTrue(User.objects.filter(email='bob@example.com').exists())


class SkillTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            email='carol@example.com',
            password='pass123',
            name='Carol',
            surname='Brown',
        )

    def setUp(self):
        self.client.force_login(self.user)

    def test_skills_autocomplete(self):
        from users.models import Skill
        Skill.objects.create(name='Python')
        resp = self.client.get(reverse('users:skills_autocomplete') + '?q=Py')
        self.assertEqual(resp.status_code, HTTPStatus.OK)
        data = resp.json()
        self.assertEqual(data[0]['name'], 'Python')

    def test_add_skill_by_name(self):
        resp = self.client.post(
            reverse('users:skill_add', kwargs={'pk': self.user.pk}),
            {'name': 'Django'}
        )
        self.assertEqual(resp.status_code, HTTPStatus.OK)
        data = resp.json()
        self.assertTrue(data['created'])
        self.assertTrue(data['added'])
        self.assertTrue(self.user.skills.filter(name='Django').exists())

    def test_remove_skill(self):
        from users.models import Skill
        skill = Skill.objects.create(name='React')
        self.user.skills.add(skill)
        resp = self.client.post(
            reverse('users:skill_remove', kwargs={
                    'pk': self.user.pk, 'skill_pk': skill.pk})
        )
        self.assertEqual(resp.status_code, HTTPStatus.OK)
        self.assertFalse(self.user.skills.filter(pk=skill.pk).exists())
