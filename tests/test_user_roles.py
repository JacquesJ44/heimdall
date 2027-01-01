import importlib
import os
import unittest
from datetime import timedelta
from unittest.mock import patch

from flask_jwt_extended import create_access_token, decode_token


class UserRoleTests(unittest.TestCase):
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

    def headers(self, role="superadmin", **kwargs):
        with self.app.app_context():
            token = create_access_token(identity="2", additional_claims={"role": role}, **kwargs)
        return {"Authorization": f"Bearer {token}"}

    def change_role(self, user_id, new_role, role="superadmin"):
        return self.app.test_client().put(
            f"/api/register/users/{user_id}/role",
            json={"role": new_role},
            headers=self.headers(role),
        )

    def test_superadmin_can_change_another_users_role(self):
        with patch.object(self.module.db, "get_user_access", return_value={"role": "client", "is_active": 1}), \
             patch.object(self.module.db, "update_user_role") as update, \
             patch.object(self.module.db, "log_action"):
            response = self.change_role(3, "admin")
        self.assertEqual(response.status_code, 200)
        update.assert_called_once_with(3, "admin")

    def test_rejected_role_changes_do_not_update(self):
        cases = [
            (3, "admin", "admin", "client", 403),
            (3, "owner", "superadmin", "client", 400),
            (2, "client", "superadmin", "superadmin", 400),
            (99, "admin", "superadmin", None, 404),
        ]
        for user_id, new_role, role, old_role, status in cases:
            user = {"role": old_role, "is_active": 1} if old_role else None
            with self.subTest(user_id=user_id, new_role=new_role, role=role), \
                 patch.object(self.module.db, "get_user_access", return_value=user), \
                 patch.object(self.module.db, "update_user_role") as update:
                response = self.change_role(user_id, new_role, role)
                self.assertEqual(response.status_code, status)
                update.assert_not_called()

    def test_refreshed_token_uses_the_current_role(self):
        with patch.object(self.module.db, "get_user_access", return_value={"role": "client", "is_active": 1}), \
             patch.object(self.module.db, "update_user_role"), \
             patch.object(self.module.db, "log_action"):
            response = self.app.test_client().put(
                "/api/register/users/3/role",
                json={"role": "admin"},
                headers=self.headers(expires_delta=timedelta(minutes=1)),
            )
        with self.app.app_context():
            claims = decode_token(response.json["access_token"])
        self.assertEqual(claims["role"], "client")


    def test_inactive_user_cannot_log_in(self):
        user = {"id": 3, "password": self.module.hash_password("secret"), "is_active": 0}
        with patch.object(self.module.db, "get_user_by_email", return_value=user):
            response = self.app.test_client().post(
                "/api/login", json={"email": "user@example.com", "password": "secret"}
            )
        self.assertEqual(response.status_code, 403)
        self.assertNotIn("access_token", response.json)


if __name__ == "__main__":
    unittest.main()
