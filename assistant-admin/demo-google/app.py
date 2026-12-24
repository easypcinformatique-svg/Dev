"""Demo : « Se connecter avec Google » + creation d'un dossier dans le Drive du client.

Bibliotheque standard uniquement. Droits demandes : drive.file (non sensible) + email.
Les jetons sont ecrits dans tokens.json (DEMO SEULEMENT : en production, base chiffree).
Ne jamais mettre config.json ni tokens.json dans git.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
REVOKE_URL = "https://oauth2.googleapis.com/revoke"
USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"
DRIVE_FILES = "https://www.googleapis.com/drive/v3/files"
DRIVE_UPLOAD = "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart"
SCOPES = ["openid", "email", "https://www.googleapis.com/auth/drive.file"]
DOSSIER = "Assistant administratif (demo)"
ETATS: dict[str, str] = {}  # state -> code_verifier (memoire du serveur, une seule session de demo)


def charger_config(chemin: Path = HERE / "config.json") -> dict:
    if not chemin.exists():
        raise SystemExit("config.json introuvable : copiez config.example.json en config.json et remplissez-le (voir GUIDE.md).")
    c = json.loads(chemin.read_text(encoding="utf-8"))
    for k in ("client_id", "client_secret", "redirect_uri"):
        if not c.get(k) or "COLLER_ICI" in c[k]:
            raise SystemExit(f"config.json : champ {k} a remplir (voir GUIDE.md).")
    c.setdefault("port", 8080)
    return c


def pkce() -> tuple[str, str]:
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    return verifier, challenge


def url_connexion(cfg: dict) -> str:
    state = secrets.token_urlsafe(24)
    verifier, challenge = pkce()
    ETATS[state] = verifier
    params = {"client_id": cfg["client_id"], "redirect_uri": cfg["redirect_uri"], "response_type": "code",
              "scope": " ".join(SCOPES), "state": state, "code_challenge": challenge,
              "code_challenge_method": "S256", "access_type": "offline", "prompt": "consent"}
    return AUTH_URL + "?" + urllib.parse.urlencode(params)


def _http(url: str, data: bytes | None = None, headers: dict | None = None, method: str | None = None) -> dict:
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            corps = r.read()
            return json.loads(corps) if corps else {}
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} sur {url.split('?')[0]} : {e.read().decode('utf-8', 'replace')[:300]}") from e


def echanger_code(cfg: dict, code: str, verifier: str, http=_http) -> dict:
    corps = urllib.parse.urlencode({"code": code, "client_id": cfg["client_id"], "client_secret": cfg["client_secret"],
                                    "redirect_uri": cfg["redirect_uri"], "grant_type": "authorization_code",
                                    "code_verifier": verifier}).encode()
    jetons = http(TOKEN_URL, corps, {"Content-Type": "application/x-www-form-urlencoded"}, "POST")
    jetons["obtenu_le"] = int(time.time())
    return jetons


def sauver_jetons(jetons: dict, chemin: Path = HERE / "tokens.json") -> None:
    chemin.write_text(json.dumps(jetons), encoding="utf-8")
    os.chmod(chemin, 0o600)


def creer_dossier_et_fichier(acces: str, http=_http) -> dict:
    auth = {"Authorization": f"Bearer {acces}"}
    dossier = http(DRIVE_FILES + "?fields=id,webViewLink",
                   json.dumps({"name": DOSSIER, "mimeType": "application/vnd.google-apps.folder"}).encode(),
                   {**auth, "Content-Type": "application/json"}, "POST")
    limite = "frontiere-demo"
    meta = json.dumps({"name": "Bonjour.txt", "parents": [dossier["id"]]})
    corps = (f"--{limite}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}\r\n"
             f"--{limite}\r\nContent-Type: text/plain; charset=UTF-8\r\n\r\n"
             "Bonjour. Ce fichier a ete cree par la demo de l'assistant administratif.\r\n"
             f"--{limite}--").encode()
    fichier = http(DRIVE_UPLOAD + "&fields=id,webViewLink", corps,
                   {**auth, "Content-Type": f"multipart/related; boundary={limite}"}, "POST")
    return {"dossier": dossier, "fichier": fichier}


def page(titre: str, corps: str) -> bytes:
    return (f"<!doctype html><meta charset=utf-8><title>{titre}</title><body style='font-family:sans-serif;max-width:640px;"
            f"margin:50px auto;line-height:1.5'><h1>{titre}</h1>{corps}</body>").encode()


class Handler(BaseHTTPRequestHandler):
    cfg: dict = {}

    def _send(self, code: int, contenu: bytes, ctype: str = "text/html; charset=utf-8", extra: dict | None = None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(contenu)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        if u.path == "/":
            self._send(200, page("Assistant administratif (demo)",
                "<p>Cette demo se connecte a <b>votre</b> compte Google, cree un dossier dans votre Drive et y depose un fichier. "
                "Elle ne lit pas vos mails.</p><p><a href='/login' style='padding:12px 20px;background:#1a3f73;color:#fff;"
                "border-radius:8px;text-decoration:none'>Se connecter avec Google</a></p>"
                "<p><a href='/revoquer'>Retirer l'acces</a></p>"))
        elif u.path == "/login":
            self._send(302, b"", extra={"Location": url_connexion(self.cfg)})
        elif u.path == "/callback":
            self._callback(q)
        elif u.path == "/revoquer":
            self._revoquer()
        else:
            self._send(404, page("Introuvable", "<p>Page inconnue.</p>"))

    def _callback(self, q: dict):
        if "error" in q:
            self._send(400, page("Connexion refusee", f"<p>Google a repondu : {q['error'][0]}. Aucun acces accorde.</p>"))
            return
        state, code = q.get("state", [""])[0], q.get("code", [""])[0]
        verifier = ETATS.pop(state, None)
        if not verifier or not code:
            self._send(400, page("Requete invalide", "<p>Etat de securite inconnu : recommencez depuis la page d'accueil.</p>"))
            return
        try:
            jetons = echanger_code(self.cfg, code, verifier)
            sauver_jetons(jetons)
            acces = jetons["access_token"]
            info = _http(USERINFO_URL, headers={"Authorization": f"Bearer {acces}"})
            res = creer_dossier_et_fichier(acces)
        except Exception as e:  # message lisible pour la demo
            self._send(500, page("Erreur", f"<p>{str(e)[:500]}</p>"))
            return
        self._send(200, page("Connecte", f"<p>Compte : <b>{info.get('email', '?')}</b></p>"
            f"<p>Dossier cree : <a href='{res['dossier'].get('webViewLink', '#')}' target=_blank>ouvrir dans Drive</a></p>"
            f"<p>Fichier : <a href='{res['fichier'].get('webViewLink', '#')}' target=_blank>Bonjour.txt</a></p>"
            "<p>Vous pouvez retirer l'acces ici : <a href='/revoquer'>Retirer l'acces</a>.</p>"))

    def _revoquer(self):
        p = HERE / "tokens.json"
        if not p.exists():
            self._send(200, page("Rien a retirer", "<p>Aucun jeton enregistre.</p>"))
            return
        jetons = json.loads(p.read_text(encoding="utf-8"))
        jeton = jetons.get("refresh_token") or jetons.get("access_token", "")
        try:
            _http(REVOKE_URL, urllib.parse.urlencode({"token": jeton}).encode(),
                  {"Content-Type": "application/x-www-form-urlencoded"}, "POST")
        except RuntimeError:
            pass  # deja revoque ou expire : on efface quand meme le jeton local
        p.unlink()
        self._send(200, page("Acces retire", "<p>Le jeton est revoque et efface. L'assistant n'a plus aucun acces.</p>"))

    def log_message(self, fmt, *args):  # ne jamais journaliser les codes ni les jetons
        sys.stderr.write("[demo] " + (fmt % args).split("?")[0] + "\n")


def main() -> None:
    cfg = charger_config()
    Handler.cfg = cfg
    srv = HTTPServer(("127.0.0.1", int(cfg["port"])), Handler)
    print(f"Demo prete : ouvrez http://localhost:{cfg['port']}/ (Ctrl+C pour arreter)")
    srv.serve_forever()


if __name__ == "__main__":
    main()
