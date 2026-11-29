"""Integração real, optativa: AGRO_TEST_NEON=1 python -m unittest discover -s tests."""
import os
import secrets
from unittest import TestCase, skipUnless
from uuid import uuid4

from backend.app import app
from backend.database import connect

HEADERS = {"X-Agroagua-Request": "1"}


@skipUnless(os.getenv("AGRO_TEST_NEON") == "1", "Requer execução explícita no Neon.")
class NeonIntegrationTests(TestCase):
    def test_complete_flow(self):
        app.config["TESTING"] = True
        username = "av3_test_" + uuid4().hex[:12]
        password = secrets.token_urlsafe(24)
        other_username = username + "_b"
        invalid_username = username + "_c"
        client = app.test_client()
        area = dict(name="Talhão de verificação AV3", city=2211001, crop="tomate",
                    area=1, flow=30, soil="medio", system="gotejamento", phase="prod",
                    planting="2026-11-01", lastIrrigation="2026-11-20",
                    sensors=1, clientKey="cadastro-0")

        def register(name, areas):
            return client.post("/api/auth/register", headers=HEADERS, json=dict(
                username=name, password=password, name="Verificação AV3",
                farmName="Fazenda fictícia de teste", cityId=2211001, areas=areas))

        try:
            with app.app_context(), connect() as conn:
                self.assertEqual(conn.execute("SELECT count(*) AS total FROM municipio").fetchone()["total"], 224)
                self.assertEqual(conn.execute("SELECT count(*) AS total FROM cultura").fetchone()["total"], 17)

            # A segunda área inválida deve desfazer também o usuário e a primeira área.
            response = register(invalid_username, [area, {**area, "clientKey": "invalida", "crop": "inexistente"}])
            self.assertEqual(response.status_code, 409)
            with app.app_context(), connect() as conn:
                row = conn.execute("SELECT id FROM usuario WHERE username=%s", (invalid_username,)).fetchone()
                self.assertIsNone(row)

            self.assertEqual(register(username, [area]).status_code, 201)
            records = client.get("/api/areas").get_json()["areas"]
            self.assertEqual(len(records), 1)
            original = records[0]
            area_id = original["id"]
            self.assertEqual(client.get(f"/api/areas/{area_id}").status_code, 200)
            with app.app_context(), connect() as conn:
                row = conn.execute("""
                    SELECT a.nome, a.hectares, m.nome AS cidade, c.nome AS cultura
                    FROM area a JOIN municipio m ON m.codigo_ibge=a.municipio_id
                    JOIN cultura c ON c.codigo=a.cultura_id
                    WHERE a.id=%s
                """, (area_id,)).fetchone()
                self.assertEqual(row["nome"], area["name"])
                self.assertEqual(row["hectares"], 1)
                self.assertEqual(row["cidade"], "Teresina")

            body = {**area, "name": "Talhão editado AV3", "area": 1.5, "version": original["version"]}
            updated = client.put(f"/api/areas/{area_id}", headers=HEADERS, json=body)
            self.assertEqual(updated.status_code, 200)
            self.assertEqual(updated.get_json()["area"]["version"], original["version"] + 1)
            self.assertEqual(client.put(f"/api/areas/{area_id}", headers=HEADERS, json=body).status_code, 409)

            # Criação repetida retorna o mesmo registro, mesmo após uma resposta perdida.
            new = {**area, "clientKey": "segunda-area"}
            first = client.post("/api/areas", headers=HEADERS, json=new)
            second = client.post("/api/areas", headers=HEADERS, json=new)
            self.assertEqual(first.status_code, 201)
            self.assertEqual(first.get_json()["area"]["id"], second.get_json()["area"]["id"])
            self.assertEqual(len(client.get("/api/areas").get_json()["areas"]), 2)

            # Sessão nova confirma recuperação da persistência do banco.
            client = app.test_client()
            self.assertEqual(client.get("/api/areas").status_code, 401)
            self.assertEqual(client.post("/api/auth/login", headers=HEADERS,
                             json=dict(username=username, password=password)).status_code, 200)
            recovered = client.get(f"/api/areas/{area_id}").get_json()["area"]
            self.assertEqual(recovered["name"], "Talhão editado AV3")
            self.assertEqual(recovered["area"], 1.5)

            # Um segundo proprietário não pode ler, editar ou excluir o registro.
            owner_client = client
            client = app.test_client()
            self.assertEqual(register(other_username, []).status_code, 201)
            self.assertEqual(client.get(f"/api/areas/{area_id}").status_code, 404)
            self.assertEqual(client.put(f"/api/areas/{area_id}", headers=HEADERS, json=recovered).status_code, 409)
            self.assertEqual(client.delete(f"/api/areas/{area_id}", headers=HEADERS,
                                          json={"version": recovered["version"]}).status_code, 409)
            self.assertEqual(client.get("/api/farms").status_code, 403)
            client = owner_client

            self.assertEqual(client.delete(f"/api/areas/{area_id}", headers=HEADERS,
                                          json={"version": recovered["version"]}).status_code, 204)
            self.assertEqual(client.get(f"/api/areas/{area_id}").status_code, 404)
            with app.app_context(), connect() as conn:
                self.assertIsNone(conn.execute("SELECT id FROM area WHERE id=%s", (area_id,)).fetchone())
            self.assertEqual(client.post("/api/auth/logout", headers=HEADERS, json={}).status_code, 204)
            self.assertEqual(client.get("/api/areas").status_code, 401)
        finally:
            # Remove exclusivamente as contas aleatórias e registros criados neste teste.
            with app.app_context(), connect() as conn:
                for name in (username, other_username, invalid_username):
                    conn.execute("DELETE FROM area WHERE usuario_id IN (SELECT id FROM usuario WHERE username=%s)", (name,))
                    conn.execute("DELETE FROM usuario WHERE username=%s", (name,))
