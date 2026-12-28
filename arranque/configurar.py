#!/usr/bin/env python3
"""Primeira configuração do Metabase: conta local do aluno, base Kamba e mapa de Angola. Pode correr várias vezes."""
import json, os, re, secrets, sys, time, urllib.request, urllib.error
B = os.environ.get("MB_TESTE", "http://127.0.0.1:3001")
DB = os.path.abspath(sys.argv[1])
MAPA = "https://raw.githubusercontent.com/Fernando2300/maps/refs/heads/main/angola.json"
DOMINIO = "academia.gconecta.com"   # só identifica o aluno; não é uma caixa de correio
TRAB = os.environ.get("TRAB") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".metabase")
ACESSO = os.path.join(TRAB, "acesso.json")

def criar_acesso():
    """Conta própria do aluno: nome do GitHub e palavra-passe gerada neste ambiente."""
    nome = re.sub(r"[^A-Za-z0-9-]", "", os.environ.get("GITHUB_USER", "")) or "aluno"
    letras = "abcdefghjkmnpqrstuvwxyz"
    senha = "Kamba-" + "".join(secrets.choice(letras) for _ in range(4)) + "-" + "".join(secrets.choice("23456789") for _ in range(4))
    a = {"nome": nome, "email": f"{nome.lower()}@{DOMINIO}", "senha": senha}
    with os.fdopen(os.open(ACESSO, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f: json.dump(a, f)
    return a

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
if os.path.exists(ACESSO): A = json.load(open(ACESSO))
elif p.get("has-user-setup"):   # ambientes criados antes das contas individuais
    A = {"nome": "Aluno", "email": "aluno@example.com", "senha": "Kamba-2026-dados"}
    json.dump(A, open(ACESSO, "w"))
else: A = criar_acesso()
NOME, EMAIL, SENHA = A["nome"], A["email"], A["senha"]
if not p.get("has-user-setup"):
    pedir("POST", "/api/setup", {"token": p["setup-token"],
        "user": {"email": EMAIL, "password": SENHA, "password_confirm": SENHA, "first_name": NOME, "last_name": "Academia Conecta", "site_name": "Academia Conecta"},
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
