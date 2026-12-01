"""Contratos HTTP e validação. A integração real requer DATABASE_URL configurada."""
from unittest import TestCase
from unittest.mock import patch

from backend.app import app
from backend.database import area_values
from werkzeug.exceptions import BadRequest

HEADERS = {"X-Agroagua-Request": "1"}
VALID = dict(name="Tomate", city=2211001, crop="tomate", area=1, flow=30,
             soil="medio", system="gotejamento", phase="prod",
             planting="2026-11-01", lastIrrigation="2026-11-18", sensors=1,
             clientKey="teste-repetivel", version=1)


class DatabaseContractTests(TestCase):
    def setUp(self):
        app.config.update(TESTING=True, SECRET_KEY="teste-somente")
        self.client = app.test_client()

    def sign_in(self):
        with self.client.session_transaction() as session:
            session["user_id"] = 17

    def test_requires_server_session(self):
        self.assertEqual(self.client.get("/api/areas").status_code, 401)
        self.assertEqual(self.client.post("/api/areas", json=VALID, headers=HEADERS).status_code, 401)

    @patch("backend.app.requests.post")
    def test_chat_requires_server_session(self, groq_post):
        response = self.client.post("/api/chat", json={"message": "oi"})
        self.assertEqual(response.status_code, 401)
        self.sign_in()
        self.assertEqual(self.client.post("/api/auth/logout", headers=HEADERS).status_code, 204)
        response = self.client.post("/api/chat", json={"message": "oi"})
        self.assertEqual(response.status_code, 401)
        groq_post.assert_not_called()

    @patch("backend.app.requests.post")
    def test_chat_works_with_server_session(self, groq_post):
        self.sign_in()
        groq_post.return_value.status_code = 200
        groq_post.return_value.json.return_value = {
            "choices": [{"message": {"content": "Olá!"}}]
        }
        with patch.dict("os.environ", {"GROQ_API_KEY": "test-key"}):
            response = self.client.post("/api/chat", json={"message": "oi"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"reply": "Olá!"})
        groq_post.assert_called_once()

    def test_rejects_cross_site_write(self):
        self.sign_in()
        self.assertEqual(self.client.post("/api/areas", json=VALID).status_code, 403)
        headers = {**HEADERS, "Sec-Fetch-Site": "cross-site"}
        self.assertEqual(self.client.post("/api/areas", json=VALID, headers=headers).status_code, 403)

    def test_rejects_invalid_numbers_dates_and_domains(self):
        with app.test_request_context():
            for changed in ({"area": 0}, {"area": float("nan")}, {"flow": float("inf")},
                            {"planting": "2026-02-31"}, {"soil": "desconhecido"},
                            {"system": "outro"}, {"sensors": -1}):
                with self.subTest(changed=changed):
                    with self.assertRaises(BadRequest):
                        area_values({**VALID, **changed})

    @patch("backend.database.connect")
    def test_list_is_scoped_to_owner(self, connect):
        self.sign_in()
        conn = connect.return_value.__enter__.return_value
        conn.execute.return_value.fetchall.return_value = []
        response = self.client.get("/api/areas")
        self.assertEqual(response.json, {"areas": []})
        sql, params = conn.execute.call_args.args
        self.assertIn("usuario_id=%s", sql)
        self.assertEqual(params, (17,))

    @patch("backend.database.connect")
    def test_stale_update_returns_conflict(self, connect):
        self.sign_in()
        conn = connect.return_value.__enter__.return_value
        conn.execute.return_value.fetchone.return_value = None
        response = self.client.put("/api/areas/5", json=VALID, headers=HEADERS)
        self.assertEqual(response.status_code, 409)
        sql, params = conn.execute.call_args.args
        self.assertIn("versao=%s", sql)
        self.assertEqual(params[-3:], (5, 17, 1))

    @patch("backend.database.connect")
    def test_delete_checks_owner_and_version(self, connect):
        self.sign_in()
        conn = connect.return_value.__enter__.return_value
        conn.execute.return_value.fetchone.return_value = {"id": 5}
        response = self.client.delete("/api/areas/5", json={"version": 2}, headers=HEADERS)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(conn.execute.call_args.args[1], (5, 17, 2))

    @patch("backend.database.connect")
    def test_database_error_does_not_expose_connection_details(self, connect):
        import psycopg
        self.sign_in()
        connect.side_effect = psycopg.OperationalError("postgresql://secret@private-host/db")
        response = self.client.get("/api/areas")
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("secret", response.get_data(as_text=True))
