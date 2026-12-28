#!/usr/bin/env python3
"""Primeira configuração do Metabase: conta local do aluno, base Kamba e mapa de Angola. Pode correr várias vezes."""
import json, os, sys, time, urllib.request, urllib.error
B = os.environ.get("MB_TESTE", "http://127.0.0.1:3001")
DB = os.path.abspath(sys.argv[1])
MAPA = "https://raw.githubusercontent.com/Fernando2300/maps/refs/heads/main/angola.json"
# Conta só deste ambiente: a porta é privada e só o dono do Codespace lhe acede.
EMAIL, SENHA = "aluno@example.com", "Kamba-2026-dados"

def pedir(m, u, corpo=None, sessao=None):
    h = {"Content-Type": "application/json"}
    if sessao: h["X-Metabase-Session"] = sessao
    r = urllib.request.Request(B + u, method=m, headers=h, data=None if corpo is None else json.dumps(corpo).encode())
    with urllib.request.urlopen(r, timeout=60) as x:
        t = x.read().decode()
        return json.loads(t) if t.strip() else None

for _ in range(240):
    try:
        if pedir("GET", "/api/health").get("status") == "ok": break
    except Exception: pass
    time.sleep(3)
else: sys.exit("O Metabase não arrancou a tempo.")

p = pedir("GET", "/api/session/properties")
if not p.get("has-user-setup"):
    pedir("POST", "/api/setup", {"token": p["setup-token"],
        "user": {"email": EMAIL, "password": SENHA, "password_confirm": SENHA, "first_name": "Aluno", "last_name": "Academia Conecta", "site_name": "Academia Conecta"},
        "prefs": {"site_name": "Academia Conecta", "site_locale": "pt_BR", "allow_tracking": False}})
    print("Conta criada.")
try: s = pedir("POST", "/api/session", {"username": EMAIL, "password": SENHA})["id"]
except urllib.error.HTTPError as e:
    if e.code in (400, 401): print("O aluno mudou a palavra-passe; nada a configurar."); sys.exit(0)
    raise
bases = pedir("GET", "/api/database", sessao=s); bases = bases.get("data", bases) if isinstance(bases, dict) else bases
if not any(b["name"] == "Kamba Comercial" for b in bases):
    pedir("POST", "/api/database", {"name": "Kamba Comercial", "engine": "sqlite", "details": {"db": DB}, "is_full_sync": True}, s); print("Base ligada.")
mapas = pedir("GET", "/api/session/properties", sessao=s).get("custom-geojson") or {}
if not any(m.get("name") == "Angola" for m in mapas.values()):
    novos = {k: v for k, v in mapas.items() if not v.get("builtin")}
    novos["angola"] = {"name": "Angola", "url": MAPA, "region_key": "Nome_Prov", "region_name": "Nome_Prov"}
    try: pedir("PUT", "/api/setting/custom-geojson", {"value": novos}, s); print("Mapa ligado.")
    except urllib.error.HTTPError as e: print("Aviso: mapa não configurado:", e.code, e.read()[:300])
# Números e datas à portuguesa: 15 000,50 e 28/12/2026
if not pedir("GET", "/api/session/properties", sessao=s).get("custom-formatting"):
    try: pedir("PUT", "/api/setting/custom-formatting", {"value": {"type/Number": {"number_separators": ", "}, "type/Temporal": {"date_style": "D/M/YYYY", "time_style": "HH:mm"}}}, s); print("Formato dos números definido.")
    except urllib.error.HTTPError as e: print("Aviso: formato não definido:", e.code, e.read()[:300])
print("Configuração concluída.")
