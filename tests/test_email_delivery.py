import importlib
import os
import unittest
from email import message_from_bytes
from unittest.mock import patch

from flask import Flask
from flask_jwt_extended import create_access_token
from flask_mail import Mail, Message

from email_delivery import (
    EmailDeliveryDisabled,
    TEST_RECIPIENT,
    TEST_SENDER,
    configure_mail,
    send_email,
)


class EmailDeliveryTests(unittest.TestCase):
    def create_mail(self, variables):
        app = Flask(__name__)
        with patch.dict(os.environ, variables, clear=True):
            configure_mail(app)
        return app, Mail(app)

    def test_delivery_is_disabled_by_default(self):
        app, mail = self.create_mail({})
        with app.app_context(), patch.object(mail, "send") as send:
            message = Message("Test", recipients=["customer@example.com"])
            with self.assertRaises(EmailDeliveryDisabled):
                send_email(mail, message)
            send.assert_not_called()
        self.assertTrue(mail.state.suppress)

    def test_inbox_rewrites_all_recipients_and_ignores_smtp_settings(self):
        app, mail = self.create_mail({
            "MAIL_DELIVERY_MODE": "inbox",
            "MAIL_SERVER": "smtp.example.com",
            "MAIL_USERNAME": "real-account",
            "MAIL_PASSWORD": "real-password",
        })
        self.assertEqual(mail.state.server, "127.0.0.1")
        self.assertEqual(mail.state.port, 1025)
        self.assertIsNone(mail.state.username)
        with app.app_context(), patch.object(mail, "send") as send:
            original = Message(
                "Test",
                sender="sender@example.com",
                recipients=["to@example.com"],
                cc=["cc@example.com"],
                bcc=["bcc@example.com"],
            )
            send_email(mail, original)
            captured = send.call_args.args[0]
            self.assertEqual(captured.sender, TEST_SENDER)
            self.assertEqual(captured.send_to, {TEST_RECIPIENT})
            self.assertEqual(captured.extra_headers["X-Heimdall-Original-To"], "to@example.com")
            self.assertEqual(captured.extra_headers["X-Heimdall-Original-Bcc"], "bcc@example.com")
            self.assertEqual(original.send_to, {"to@example.com", "cc@example.com", "bcc@example.com"})

    def test_live_delivery_requires_explicit_mode_and_preserves_message(self):
        app, mail = self.create_mail({
            "MAIL_DELIVERY_MODE": "live",
            "MAIL_SERVER": "smtp.example.com",
            "MAIL_PORT": "587",
            "MAIL_USE_TLS": "True",
            "MAIL_USERNAME": "sender@example.com",
            "MAIL_PASSWORD": "password",
        })
        self.assertEqual(mail.state.server, "smtp.example.com")
        self.assertTrue(mail.state.use_tls)
        with app.app_context(), patch.object(mail, "send") as send:
            message = Message("Test", recipients=["customer@example.com"])
            send_email(mail, message)
            send.assert_called_once_with(message)

    def test_invalid_mode_fails_closed(self):
        with self.assertRaisesRegex(RuntimeError, "MAIL_DELIVERY_MODE"):
            self.create_mail({"MAIL_DELIVERY_MODE": "production"})

    def test_live_delivery_requires_smtp_server_and_valid_port(self):
        with self.assertRaisesRegex(RuntimeError, "MAIL_SERVER must be set"):
            self.create_mail({"MAIL_DELIVERY_MODE": "live", "MAIL_PORT": "587"})
        for port in ("", "not-a-port", "0", "65536"):
            with self.subTest(port=port):
                with self.assertRaisesRegex(RuntimeError, "MAIL_PORT must be a valid port"):
                    self.create_mail({
                        "MAIL_DELIVERY_MODE": "live",
                        "MAIL_SERVER": "smtp.example.com",
                        "MAIL_PORT": port,
                    })

    def test_invalid_runtime_mode_does_not_send(self):
        app, mail = self.create_mail({"MAIL_DELIVERY_MODE": "inbox"})
        app.config["MAIL_DELIVERY_MODE"] = "unexpected"
        with app.app_context(), patch.object(mail, "send") as send:
            with self.assertRaisesRegex(RuntimeError, "Invalid email delivery mode"):
                send_email(mail, Message("Test", recipients=["customer@example.com"]))
            send.assert_not_called()


class BulkEmailTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        variables = {
            "MAIL_DELIVERY_MODE": "inbox",
            "SECRET_KEY": "test-secret",
            "JWT_SECRET_KEY": "test-only-jwt-secret-at-least-32-bytes",
        }
        with patch.dict(os.environ, variables, clear=True), patch("dotenv.load_dotenv"):
            cls.module = importlib.import_module("app")
        cls.app = cls.module.app
        cls.app.config["TESTING"] = True
        with cls.app.app_context():
            cls.token = create_access_token(identity="2", additional_claims={"role": "superadmin"})

    def test_test_inbox_accepts_fictional_addresses_without_recording_a_send(self):
        with patch.dict(self.app.config, {"MAIL_DELIVERY_MODE": "inbox"}), \
             patch.object(self.module.db, "get_mail", return_value=("client@example.invalid",)), \
             patch.object(self.module.db, "get_site_by_id", return_value={"id": 1, "name": "Example"}), \
             patch.object(self.module.db, "save_mail") as save, \
             patch.object(self.module, "send_email") as send:
            response = self.app.test_client().post(
                "/api/send_bulk_email",
                json={"site_id": 1, "subject": "Test", "body": "Hello"},
                headers={"Authorization": f"Bearer {self.token}"},
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "captured")
        self.assertEqual(response.json["captured_for"], "1 out of 1")
        send.assert_called_once()
        save.assert_not_called()

    def test_management_addresses_are_blind_copied_once(self):
        site = {
            "id": 1,
            "name": "Example",
            "management_emails": "CLIENT@example.invalid, boss@example.invalid, broken",
        }
        with patch.dict(self.app.config, {"MAIL_DELIVERY_MODE": "inbox"}), \
             patch.object(self.module.db, "get_mail", return_value=("client@example.invalid",)), \
             patch.object(self.module.db, "get_site_by_id", return_value=site), \
             patch.object(self.module, "send_email") as send:
            response = self.app.test_client().post(
                "/api/send_bulk_email",
                json={"site_id": 1, "subject": "Test", "body": "Hello"},
                headers={"Authorization": f"Bearer {self.token}"},
            )
        self.assertEqual(
            send.call_args.args[1].bcc,
            ["client@example.invalid", "boss@example.invalid"],
        )
        self.assertEqual(response.json["management_copies"], 1)
        self.assertEqual(response.json["invalid_emails"], ["broken"])

    def test_live_bulk_email_does_not_reveal_any_recipient(self):
        hidden = ["tenant1@example.com", "tenant2@example.com", "manager@example.com"]
        site = {"id": 1, "name": "Example", "management_emails": hidden[2]}
        with patch.dict(self.app.config, {"MAIL_DELIVERY_MODE": "live"}), \
             patch.dict(os.environ, {"MAIL_DEFAULT_SENDER": "office@example.com"}), \
             patch.object(self.module, "is_valid_email", return_value=True), \
             patch.object(self.module.db, "get_mail", return_value=(", ".join(hidden[:2]),)), \
             patch.object(self.module.db, "get_site_by_id", return_value=site), \
             patch.object(self.module.db, "save_mail"), \
             patch("flask_mail.smtplib.SMTP") as smtp:
            response = self.app.test_client().post(
                "/api/send_bulk_email",
                json={"site_id": 1, "subject": "Test", "body": "Hello"},
                headers={"Authorization": f"Bearer {self.token}"},
            )
        self.assertEqual(response.status_code, 200)
        _, envelope, raw = smtp.return_value.sendmail.call_args.args[:3]
        self.assertEqual(set(envelope), {"office@example.com", *hidden})
        parsed = message_from_bytes(raw)
        self.assertEqual(parsed["To"], "office@example.com")
        self.assertIsNone(parsed["Cc"])
        self.assertIsNone(parsed["Bcc"])
        for address in hidden:
            self.assertNotIn(address.encode(), raw)

    def test_management_email_input_is_normalised_and_validated(self):
        with patch.dict(self.app.config, {"MAIL_DELIVERY_MODE": "inbox"}):
            self.assertEqual(
                self.module.clean_management_emails("a@example.invalid;\nb@example.invalid, A@example.invalid,"),
                ("a@example.invalid, b@example.invalid", None),
            )
            self.assertEqual(self.module.clean_management_emails(""), (None, None))
            value, error = self.module.clean_management_emails("a@example.invalid, nope")
        self.assertIsNone(value)
        self.assertIn("nope", error)

    def test_disabled_bulk_email_returns_error_without_querying_or_sending(self):
        with patch.dict(self.app.config, {"MAIL_DELIVERY_MODE": "disabled"}), \
             patch.object(self.module.db, "get_mail") as get_mail, \
             patch.object(self.module, "send_email") as send:
            response = self.app.test_client().post(
                "/api/send_bulk_email",
                json={"site_id": 1, "subject": "Test", "body": "Hello"},
                headers={"Authorization": f"Bearer {self.token}"},
            )
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json["msg"], "Email delivery is disabled")
        get_mail.assert_not_called()
        send.assert_not_called()

    def test_inbox_failure_returns_error_without_recording_a_send(self):
        with patch.dict(self.app.config, {"MAIL_DELIVERY_MODE": "inbox"}), \
             patch.object(self.module.db, "get_mail", return_value=("client@example.invalid",)), \
             patch.object(self.module.db, "get_site_by_id", return_value={"id": 1, "name": "Example"}), \
             patch.object(self.module.db, "save_mail") as save, \
             patch.object(self.module, "send_email", side_effect=OSError("Inbox unavailable")), \
             self.assertLogs(self.app.logger, level="ERROR"):
            response = self.app.test_client().post(
                "/api/send_bulk_email",
                json={"site_id": 1, "subject": "Test", "body": "Hello"},
                headers={"Authorization": f"Bearer {self.token}"},
            )
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json["status"], "error")
        save.assert_not_called()


if __name__ == "__main__":
    unittest.main()
