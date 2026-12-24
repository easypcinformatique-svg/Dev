import json
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import app  # noqa: E402

CFG = {"client_id": "id.apps.googleusercontent.com", "client_secret": "s", "redirect_uri": "http://localhost:8080/callback"}


class TestDemo(unittest.TestCase):
    def test_url_connexion(self):
        q = parse_qs(urlparse(app.url_connexion(CFG)).query)
        self.assertEqual(q["response_type"], ["code"])
        self.assertEqual(q["code_challenge_method"], ["S256"])
        self.assertEqual(q["access_type"], ["offline"])
        scopes = q["scope"][0].split()
        self.assertIn("https://www.googleapis.com/auth/drive.file", scopes)
        # aucun droit Gmail ni Drive complet dans la demo
        self.assertFalse([s for s in scopes if "gmail" in s or s.endswith("/auth/drive")])
        self.assertIn(q["state"][0], app.ETATS)

    def test_pkce_coherent(self):
        import base64, hashlib
        v, c = app.pkce()
        self.assertEqual(c, base64.urlsafe_b64encode(hashlib.sha256(v.encode()).digest()).rstrip(b"=").decode())

    def test_echange_code_envoie_le_verifier(self):
        vu = {}
        def faux(url, data=None, headers=None, method=None):
            vu.update(parse_qs(data.decode())); vu["url"] = url
            return {"access_token": "a", "refresh_token": "r"}
        j = app.echanger_code(CFG, "CODE", "VERIF", http=faux)
        self.assertEqual(vu["code_verifier"], ["VERIF"])
        self.assertEqual(vu["grant_type"], ["authorization_code"])
        self.assertEqual(j["refresh_token"], "r")

    def test_creation_dossier_et_fichier(self):
        appels = []
        def faux(url, data=None, headers=None, method=None):
            appels.append((url, headers))
            return {"id": f"id{len(appels)}", "webViewLink": "https://x"}
        res = app.creer_dossier_et_fichier("TOK", http=faux)
        self.assertEqual(len(appels), 2)
        self.assertTrue(all(h["Authorization"] == "Bearer TOK" for _, h in appels))
        self.assertIn("multipart/related", appels[1][1]["Content-Type"])
        self.assertEqual(res["dossier"]["id"], "id1")

    def test_jetons_ecrits_en_600(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "tokens.json"
            app.sauver_jetons({"a": 1}, p)
            self.assertEqual(p.stat().st_mode & 0o777, 0o600)
            self.assertEqual(json.loads(p.read_text()), {"a": 1})

    def test_config_incomplete_refusee(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "c.json"
            p.write_text(json.dumps({"client_id": "COLLER_ICI", "client_secret": "x", "redirect_uri": "y"}))
            with self.assertRaises(SystemExit):
                app.charger_config(p)


if __name__ == "__main__":
    unittest.main()
