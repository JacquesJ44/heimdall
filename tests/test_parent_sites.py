import importlib
import os
import unittest
from unittest.mock import patch

from flask_jwt_extended import create_access_token


SITES = [
    {"id": 1, "name": "Parent", "parent_id": None},
    {"id": 2, "name": "Child", "parent_id": 1},
    {"id": 3, "name": "Single", "parent_id": None},
]


class ParentSiteTests(unittest.TestCase):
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

    def test_parent_rules(self):
        cases = [
            ("", None, None, True),
            ("1", 3, 1, True),
            (3, 3, None, False),     # itself
            (2, 3, None, False),     # parent is already a child
            (3, 1, None, False),     # site has children
            (99, None, None, False),
            ("abc", None, None, False),
        ]
        with patch.object(self.module.db, "get_all_sites", return_value=SITES):
            for parent_id, site_id, expected, valid in cases:
                with self.subTest(parent_id=parent_id, site_id=site_id):
                    result, error = self.module.validate_parent_site(parent_id, site_id)
                    self.assertEqual(result, expected)
                    self.assertEqual(error is None, valid)

    def test_parent_with_children_cannot_be_deleted(self):
        with patch.object(self.module.db, "get_all_sites", return_value=SITES), \
             patch.object(self.module.db, "delete_site") as delete:
            response = self.app.test_client().delete(
                "/api/sites/deletesite",
                json={"id": 1},
                headers={"Authorization": f"Bearer {self.token}"},
            )
        self.assertEqual(response.status_code, 400)
        delete.assert_not_called()


if __name__ == "__main__":
    unittest.main()
