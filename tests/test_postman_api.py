import os
import json
import datetime
import urllib.request
import urllib.error
import ssl

BASE_URL = "https://tactiscloud.no-ip.net:31506/novigest-api"

def load_token():
    with open(".env") as f:
        for line in f:
            if line.startswith("NOVIGEST-API-TOKEN"):
                return line.split("=", 1)[1].strip()
    return ""

TOKEN = load_token()
ssl_ctx = ssl.create_default_context()
ssl_ctx.check_hostname = False
ssl_ctx.verify_mode = ssl.CERT_NONE

def test_endpoint(name, method, path, body=None):
    url = BASE_URL + path
    print(f"\n============================================\n🔹 {name}\n   {method} {url}")
    data = json.dumps(body).encode() if body else None
    headers = {"Content-Type": "application/json", "Accept": "application/json", "novigest-api-token": TOKEN}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, context=ssl_ctx, timeout=15) as resp:
            raw = resp.read()
            status = resp.status
    except urllib.error.HTTPError as e:
        raw = e.read()
        status = e.code
    except Exception as exc:
        raw = str(exc).encode()
        status = 0
    try:
        parsed = json.loads(raw)
        preview = json.dumps(parsed, ensure_ascii=False, indent=2)
    except:
        preview = raw.decode(errors="replace")
    
    icon = "✅" if (200 <= status < 300) else "❌"
    print(f"   {icon} Status: {status}")
    print(f"   Resposta: {preview[:800]}")

endpoints = [
    ("Listar clínicas", "GET", "/clinicas"),
    ("Listar médicos clínica 3", "GET", "/medicos?clinicaId=3"),
    ("Especialidades", "GET", "/consultas/especialidades"),
    ("Vagas", "GET", "/consultas/vagas?clinicaId=3&dataInicio=2026-03-10&dataFim=2026-03-20"),
    ("Consultas Todas", "GET", "/consultas/todas?clinicaId=3"),
    ("Pacientes Aniversários", "GET", f"/pacientes/aniversarios?data={datetime.date.today().isoformat()}"),
    ("Pacientes Pesquisa Contacto", "GET", "/pacientes/pesquisa?contacto=919000000"),
    ("Pacientes Pesquisa Nome", "GET", "/pacientes/pesquisa?nome=Pedro"),
    ("Pacientes Consultas", "GET", "/pacientes/consultas?pacienteId=1"),
    ("Entidades Ativas", "GET", "/entidades/ativas"),
    ("Consultas Atos", "GET", "/consultas/atos"),
    ("Consultas Estados", "GET", "/consultas/estados"),
    ("Consultas Atos e Medicos", "GET", "/consultas/atosemedicos"),
    ("Consultas Ultimas", "GET", f"/consultas/ultimas?dataInicio={(datetime.date.today()-datetime.timedelta(days=7)).isoformat()}&dataFim={datetime.date.today().isoformat()}"),
    ("Consultas Pesquisa", "GET", f"/consultas/pesquisa?dataInicio={(datetime.date.today()-datetime.timedelta(days=7)).isoformat()}&dataFim={datetime.date.today().isoformat()}"),
    ("Orçamentos Pesquisa", "GET", f"/orcamentos/pesquisa?dataInicio={(datetime.date.today()-datetime.timedelta(days=7)).isoformat()}&dataFim={datetime.date.today().isoformat()}"),
    ("Comunicacao Tipos", "GET", "/comunicacao/tipos"),
]

for name, method, path in endpoints:
    test_endpoint(name, method, path)
