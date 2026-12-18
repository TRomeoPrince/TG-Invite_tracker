import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch


# The webhook imports platform packages that are installed in Catalyst.
# Stub them here because these tests exercise only the pure datastore decisions.
flask_stub = types.ModuleType("flask")
flask_stub.Request = type("Request", (), {})
flask_stub.jsonify = lambda value: value
flask_stub.make_response = lambda value, status=200: (value, status)
sys.modules.setdefault("flask", flask_stub)

requests_stub = types.ModuleType("requests")
requests_stub.post = lambda *args, **kwargs: None
sys.modules.setdefault("requests", requests_stub)

catalyst_stub = types.ModuleType("zcatalyst_sdk")
catalyst_stub.initialize = lambda *args, **kwargs: None
sys.modules.setdefault("zcatalyst_sdk", catalyst_stub)

SOURCE = Path(__file__).resolve().parents[1] / "functions" / "telegram_webhook" / "main.py"
SPEC = importlib.util.spec_from_file_location("telegram_webhook_main", SOURCE)
webhook = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = webhook
SPEC.loader.exec_module(webhook)


class FakeTable:
    def __init__(self):
        self.updates = []
        self.inserts = []

    def update_row(self, row):
        self.updates.append(row)

    def insert_row(self, row):
        self.inserts.append(row)


class FakeDatastore:
    def __init__(self):
        self.tables = {}

    def table(self, name):
        return self.tables.setdefault(name, FakeTable())


class FakeApp:
    def __init__(self):
        self.store = FakeDatastore()

    def datastore(self):
        return self.store


class DatastoreWriteOptimizationTests(unittest.TestCase):
    def test_unchanged_user_profile_does_not_update(self):
        app = FakeApp()
        existing = {
            "ROWID": "u1",
            "Username": "romeo",
            "FirstName": "Romeo",
            "LastName": "Prince",
        }
        with patch.object(webhook, "_find_one", return_value=existing):
            webhook._upsert_user(app, {
                "id": 10, "username": "romeo",
                "first_name": "Romeo", "last_name": "Prince",
            })
        table = app.store.table(webhook.USERS)
        self.assertEqual(table.updates, [])
        self.assertEqual(table.inserts, [])

    def test_changed_user_profile_updates_once(self):
        app = FakeApp()
        existing = {
            "ROWID": "u1",
            "Username": "old_name",
            "FirstName": "Romeo",
            "LastName": "Prince",
        }
        with patch.object(webhook, "_find_one", return_value=existing):
            webhook._upsert_user(app, {
                "id": 10, "username": "new_name",
                "first_name": "Romeo", "last_name": "Prince",
            })
        table = app.store.table(webhook.USERS)
        self.assertEqual(len(table.updates), 1)
        self.assertEqual(table.updates[0]["Username"], "new_name")

    def test_unchanged_chat_metadata_does_not_update(self):
        app = FakeApp()
        existing = {"ROWID": "c1", "Title": "Community", "ChatType": "supergroup"}
        with patch.object(webhook, "_find_one", return_value=existing):
            webhook._upsert_chat(app, {
                "id": -1001, "title": "Community", "type": "supergroup",
            })
        table = app.store.table(webhook.CHATS)
        self.assertEqual(table.updates, [])
        self.assertEqual(table.inserts, [])

    def test_duplicate_join_for_active_referral_does_not_increment_or_write(self):
        app = FakeApp()
        existing = {
            "ROWID": "r1", "Active": True, "JoinCount": 3,
            "InviterID": "20", "Method": "INVITE_LINK",
        }
        with patch.object(webhook, "_find_one", return_value=existing):
            is_new = webhook._record_referral(app, -1001, 30, 20, "INVITE_LINK")
        table = app.store.table(webhook.REFERRALS)
        self.assertFalse(is_new)
        self.assertEqual(table.updates, [])
        self.assertEqual(table.inserts, [])

    def test_real_rejoin_reactivates_and_increments_once(self):
        app = FakeApp()
        existing = {"ROWID": "r1", "Active": False, "JoinCount": 2}
        with patch.object(webhook, "_find_one", return_value=existing):
            is_new = webhook._record_referral(app, -1001, 30, 20, "INVITE_LINK")
        table = app.store.table(webhook.REFERRALS)
        self.assertFalse(is_new)
        self.assertEqual(table.updates, [{
            "ROWID": "r1", "Active": True, "JoinCount": 3,
        }])

    def test_already_inactive_referral_does_not_write_again(self):
        app = FakeApp()
        existing = {"ROWID": "r1", "Active": False}
        with patch.object(webhook, "_find_one", return_value=existing):
            webhook._mark_left(app, -1001, 30)
        self.assertEqual(app.store.table(webhook.REFERRALS).updates, [])

    def test_unchanged_welcome_settings_do_not_update_or_double_read(self):
        app = FakeApp()
        existing = {
            "ROWID": "s1", "Enabled": True,
            "Message": webhook.DEFAULT_WELCOME,
        }
        with patch.object(webhook, "_find_one", return_value=existing) as find:
            result = webhook._save_welcome_settings(app, -1001)
        table = app.store.table(webhook.SETTINGS)
        self.assertEqual(find.call_count, 1)
        self.assertEqual(table.updates, [])
        self.assertTrue(result["Enabled"])

    def test_unchanged_contest_settings_do_not_update_or_double_read(self):
        app = FakeApp()
        existing = {
            "ROWID": "c1", "Active": False,
            "Name": webhook.DEFAULT_CONTEST_NAME,
            "Prize": "", "Generation": 1,
        }
        with patch.object(webhook, "_find_one", return_value=existing) as find:
            result = webhook._save_contest(app, -1001)
        table = app.store.table(webhook.CONTESTS)
        self.assertEqual(find.call_count, 1)
        self.assertEqual(table.updates, [])
        self.assertEqual(result["Generation"], 1)


if __name__ == "__main__":
    unittest.main()
