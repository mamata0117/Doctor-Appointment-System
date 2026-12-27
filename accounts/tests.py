from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import User

PASSWORD = 'Sajilo@2083'


# makes one user of each role for the tests
class BaseTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.patient = User.objects.create_user(
            'patient@test.com', PASSWORD, name='Sita', phone='9800000001')
        cls.doctor = User.objects.create_user(
            'doctor@test.com', PASSWORD, name='Hari', phone='9800000002',
            role='doctor')
        cls.admin = User.objects.create_superuser(
            'admin@test.com', PASSWORD, name='Admin', phone='9800000003')

    def login(self, email, password=PASSWORD):
        return self.client.post(
            reverse('login'), {'username': email, 'password': password})


class UserTest(BaseTest):
    def test_roles(self):
        self.assertEqual(self.patient.role, 'patient')
        self.assertFalse(self.patient.is_staff)
        self.assertEqual(self.admin.role, 'admin')
        self.assertTrue(self.admin.is_staff)
        self.assertTrue(self.admin.is_superuser)

    def test_wrong_phone(self):
        for phone in ['980000000', '98000000011', '8800000001', '98abc00001']:
            self.patient.phone = phone
            with self.assertRaises(ValidationError):
                self.patient.full_clean()


class RegisterTest(BaseTest):
    def register(self, **extra):
        data = {'name': 'Gita', 'email': 'gita@test.com', 'phone': '9811111111',
                'password1': PASSWORD, 'password2': PASSWORD}
        data.update(extra)
        return self.client.post(reverse('patient_register'), data)

    def test_register(self):
        self.assertRedirects(self.register(), reverse('login'))
        user = User.objects.get(email='gita@test.com')
        self.assertEqual(user.role, 'patient')
        self.assertTrue(user.check_password(PASSWORD))

    def test_no_role_in_form(self):
        response = self.client.get(reverse('patient_register'))
        self.assertNotContains(response, 'name="role"')

    # someone sends role by hand, still a patient
    def test_cannot_send_role(self):
        self.register(role='admin', is_superuser='on')
        user = User.objects.get(email='gita@test.com')
        self.assertEqual(user.role, 'patient')
        self.assertFalse(user.is_superuser)

    def test_same_email(self):
        response = self.register(email='PATIENT@test.com')
        self.assertEqual(response.status_code, 200)
        self.assertIn('email', response.context['form'].errors)

    def test_bad_phone(self):
        response = self.register(phone='1234567890')
        self.assertIn('phone', response.context['form'].errors)


class LoginTest(BaseTest):
    # login, then follow after_login to the last page
    def check_login(self, email, page):
        response = self.login(email)
        self.assertRedirects(response, reverse('after_login'),
                             fetch_redirect_response=False)
        response = self.client.get(reverse('after_login'))
        self.assertRedirects(response, reverse(page))

    def test_patient_login(self):
        self.check_login('patient@test.com', 'patient_home')

    def test_doctor_login(self):
        self.check_login('doctor@test.com', 'doctor_home')

    def test_admin_login(self):
        self.check_login('admin@test.com', 'admin:index')

    def test_capital_email(self):
        self.check_login('Patient@Test.com', 'patient_home')

    def test_wrong_password(self):
        response = self.login('patient@test.com', 'wrong')
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_only_post(self):
        self.client.force_login(self.patient)
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)
        self.assertRedirects(self.client.post(reverse('logout')), reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)


class RolePageTest(BaseTest):
    def check_403(self, user, page):
        self.client.force_login(user)
        response = self.client.get(reverse(page))
        self.assertEqual(response.status_code, 403)
        self.assertTemplateUsed(response, '403.html')

    def test_patient_page(self):
        self.client.force_login(self.patient)
        response = self.client.get(reverse('patient_home'))
        self.assertContains(response, 'class="patient" id="p1"')

    def test_doctor_page(self):
        self.client.force_login(self.doctor)
        response = self.client.get(reverse('doctor_home'))
        self.assertContains(response, 'class="doctor" id="d1"')

    def test_wrong_role(self):
        self.check_403(self.doctor, 'patient_home')
        self.check_403(self.admin, 'patient_home')
        self.check_403(self.patient, 'doctor_home')
        self.check_403(self.admin, 'doctor_home')

    def test_not_logged_in(self):
        for page in ['patient_home', 'doctor_home', 'after_login']:
            url = reverse(page)
            response = self.client.get(url)
            self.assertRedirects(response, reverse('login') + '?next=' + url)


class AdminTest(BaseTest):
    def setUp(self):
        self.client.force_login(self.admin)

    def test_add_user(self):
        self.client.post(reverse('admin:accounts_user_add'), {
            'name': 'Ram', 'email': 'ram@test.com', 'phone': '9822222222',
            'role': 'doctor', 'usable_password': 'true',
            'password1': PASSWORD, 'password2': PASSWORD})
        user = User.objects.get(email='ram@test.com')
        self.assertEqual(user.role, 'doctor')
        self.assertNotEqual(user.password, PASSWORD)
        self.assertTrue(user.check_password(PASSWORD))

    # editing other details must not break the password
    def test_edit_user(self):
        url = reverse('admin:accounts_user_change', args=[self.doctor.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.client.post(url, {
            'name': 'Hari Sharma', 'email': 'doctor@test.com',
            'phone': '9800000002', 'role': 'doctor', 'is_active': 'on'})
        self.doctor.refresh_from_db()
        self.assertEqual(self.doctor.name, 'Hari Sharma')
        self.assertTrue(self.doctor.check_password(PASSWORD))

    def test_change_password(self):
        url = reverse('admin:auth_user_password_change', args=[self.doctor.pk])
        self.client.post(url, {
            'usable_password': 'true',
            'password1': 'NewPass@2083', 'password2': 'NewPass@2083'})
        self.doctor.refresh_from_db()
        self.assertTrue(self.doctor.check_password('NewPass@2083'))
