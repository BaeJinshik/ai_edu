"""CONTACT — 문의 (F-CONTACT-001 ~ 005). 기대값: notes/FEATURE_CHECKLIST.md (원본이 실제로 낸 결과)."""
from django.core import mail
from django.test import Client

from tests.base import S0TestCase, covers
from tests.compat import Page
from tests.helpers import form_errors, form_field_names, get_soup, soup_of, submission_data, text_of

FIELDS = ["subject", "your_name", "your_email", "purpose", "body"]
VALID = {"subject": "Hello", "your_name": "Tester", "your_email": "tester@example.com", "purpose": "Question", "body": "A question"}
REQUIRED = "This field is required."
THANKS = ["Thanks!", "We've received your message and will get back to you shortly."]


class ContactOnExampleData(S0TestCase):

    def setUp(self):
        self.form_page = Page.objects.get(slug="contact-us").specific
        self.submissions = self.form_page.get_submission_class()
        self.before = self.submissions.objects.count()

    def post(self, **overrides):
        return self.client.post("/contact-us/", dict(VALID, **overrides))

    @covers("F-CONTACT-001", test_id="T-CONTACT-001-FUNC-001")
    def test_contact_001_form_fields(self):
        soup = get_soup(self.client, "/contact-us/")
        self.assertEqual(form_field_names(soup), FIELDS)
        self.assertEqual([text_of(label) for label in soup.select("div.fieldWrapper label")],
                         ["Subject", "Your Name", "Your Email", "Purpose", "Body"])
        self.assertEqual(len(soup.select("div.fieldWrapper span.required")), 5)               # 5개 모두 필수(*)
        self.assertEqual(soup.select_one("input[name=your_email]").get("value"), "you@example.com")  # 기본값
        self.assertEqual([text_of(o) for o in soup.select("select[name=purpose] option")], ["Comment", "Question", "Feedback"])

    @covers("F-CONTACT-002", test_id="T-CONTACT-002-FUNC-001")
    def test_contact_002_empty_required_field_redisplays_form_without_saving(self):
        for field in FIELDS:
            with self.subTest(field):
                response = self.post(**{field: ""})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(form_field_names(soup_of(response)), FIELDS)          # 폼이 다시 나온다
                self.assertEqual(self.submissions.objects.count(), self.before)         # 저장 안 됨

    @covers("F-CONTACT-002", test_id="T-CONTACT-002-FUNC-002", quirk=True)
    def test_contact_002_quirk_only_subject_error_is_shown(self):
        # 🐞 템플릿이 form.subject.errors만 그린다(form_page.html:29-35): 나머지 항목의 오류는 문구 없이 폼만 다시 나온다
        cases = [("subject", [REQUIRED]), ("your_name", []), ("your_email", []), ("purpose", []), ("body", [])]
        for field, expected in cases:
            with self.subTest(field):
                self.assertEqual(form_errors(soup_of(self.post(**{field: ""}))), expected)

    @covers("F-CONTACT-003", test_id="T-CONTACT-003-FUNC-001")
    def test_contact_003_invalid_values_are_rejected_valid_choices_are_saved(self):
        for case_id, overrides in [("malformed email", {"your_email": "not-an-email"}), ("purpose not in list", {"purpose": "Nope"})]:
            with self.subTest(case_id):
                response = self.post(**overrides)
                self.assertEqual((response.status_code, self.submissions.objects.count()), (200, self.before))
                self.assertEqual(form_field_names(soup_of(response)), FIELDS)
        saved = self.before
        for purpose in ("Comment", "Question", "Feedback"):
            with self.subTest("purpose " + purpose):
                self.post(purpose=purpose)
                saved += 1
                self.assertEqual(self.submissions.objects.count(), saved)

    @covers("F-CONTACT-004", "F-DATA-005", test_id="T-CONTACT-004-INT-001")
    def test_contact_004_valid_submission_thanks_saved_and_mailed(self):
        # Given: 올바른 5개 값 / When: 제출 / Then: 감사 화면 + 제출 1건 저장 + 메일 1통
        response = self.post()
        self.assertEqual(response.status_code, 200)
        soup = soup_of(response)
        text = text_of(soup.select_one("div.form-page-thanks"))
        for part in THANKS:
            self.assertIn(part, text)
        self.assertEqual(form_field_names(soup), [])                                    # 폼은 더 이상 없다
        self.assertEqual(self.submissions.objects.count(), self.before + 1)
        self.assertEqual(submission_data(self.submissions.objects.latest("pk")), VALID)
        self.assertEqual(len(mail.outbox), 1)
        message = mail.outbox[0]
        self.assertEqual((message.subject, message.from_email, message.to), ("Contact message from Wagtail Demo site", "you@example.com", ["us@example.com"]))
        self.assertEqual(message.body.strip().splitlines(),
                         ["Subject: Hello", "Your Name: Tester", "Your Email: tester@example.com", "Purpose: Question", "Body: A question"])

    @covers("F-CONTACT-004", test_id="T-CONTACT-004-FUNC-001")
    def test_contact_004_default_email_value_is_accepted(self):
        self.post(your_email="you@example.com")
        self.assertEqual(self.submissions.objects.count(), self.before + 1)

    @covers("F-CONTACT-005", test_id="T-CONTACT-005-FUNC-001")
    def test_contact_005_post_without_csrf_token_is_forbidden(self):
        strict = Client(enforce_csrf_checks=True)
        with self.assertLogs("django.security.csrf", level="WARNING"):  # 403 경고 로그는 여기서 포착
            self.assertEqual(strict.post("/contact-us/", VALID).status_code, 403)
        self.assertEqual(self.submissions.objects.count(), self.before)
        # 토큰을 받아 같이 보내면 통과한다
        token = get_soup(strict, "/contact-us/").select_one("input[name=csrfmiddlewaretoken]").get("value")
        self.assertEqual(strict.post("/contact-us/", dict(VALID, csrfmiddlewaretoken=token)).status_code, 200)
        self.assertEqual(self.submissions.objects.count(), self.before + 1)
