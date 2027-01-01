import importlib.util
import os
import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent.parent
REVISION = ROOT / "migrations" / "versions" / "af1a17775d45_initial_schema.py"


def load_revision():
    spec = importlib.util.spec_from_file_location("initial_schema", REVISION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BaselineTests(unittest.TestCase):
    def test_existing_tables_and_views_are_rejected_before_ddl(self):
        revision = load_revision()
        for tables, views in [(["users"], []), (["alembic_version"], ["report"])]:
            with self.subTest(tables=tables, views=views):
                with patch.object(revision.context, "is_offline_mode", return_value=False), \
                     patch.object(revision.op, "get_bind"), \
                     patch.object(revision, "inspect") as inspect, \
                     patch.object(revision.op, "execute") as execute:
                    inspect.return_value.get_table_names.return_value = tables
                    inspect.return_value.get_view_names.return_value = views
                    with self.assertRaisesRegex(RuntimeError, "requires an empty database"):
                        revision.upgrade()
                    execute.assert_not_called()

    def test_empty_database_with_version_table_can_be_initialized(self):
        revision = load_revision()
        with patch.object(revision.context, "is_offline_mode", return_value=False), \
             patch.object(revision.op, "get_bind"), \
             patch.object(revision, "inspect") as inspect, \
             patch.object(revision.op, "execute") as execute:
            inspect.return_value.get_table_names.return_value = ["alembic_version"]
            inspect.return_value.get_view_names.return_value = []
            revision.upgrade()
            self.assertEqual(execute.call_count, 7)


class DatabaseConfigTests(unittest.TestCase):
    def load_environment(self):
        with patch("dotenv.load_dotenv"), \
             patch("alembic.context.config", SimpleNamespace(config_file_name=None), create=True), \
             patch("alembic.context.is_offline_mode", return_value=True), \
             patch("alembic.context.configure"), \
             patch("alembic.context.begin_transaction"), \
             patch("alembic.context.run_migrations"):
            return runpy.run_path(str(ROOT / "migrations" / "env.py"))

    def test_password_with_url_characters_is_preserved(self):
        env = self.load_environment()
        with patch.dict(os.environ, {
            "DB_HOST": "127.0.0.1",
            "DB_USER": "test",
            "DB_PASSWORD": "p@ss:/%word",
            "DB_NAME": "test_db",
        }, clear=True):
            self.assertEqual(env["database_url"]().password, "p@ss:/%word")

    def test_missing_database_settings_are_reported(self):
        env = self.load_environment()
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "DB_HOST, DB_USER, DB_PASSWORD, DB_NAME"):
                env["database_url"]()


if __name__ == "__main__":
    unittest.main()
