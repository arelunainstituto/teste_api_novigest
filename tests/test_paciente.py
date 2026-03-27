import os
import json
import urllib.request
import urllib.error
import ssl
from typing import Optional, Tuple, Any
import time

# ─── Configuração ───────────────────────────────────────────────────────────────

BASE_URL = "https://tactiscloud.no-ip.net:31506/novigest-api"

def load_token():
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line.startswith("NOVIGEST-API-TOKEN"):
                return line.split("=", 1)[1].strip()
    raise RuntimeError("Token não encontrado no .env")

TOKEN = load_token()

ssl_ctx = ssl.create_default_context()
ssl_ctx.check_hostname = False
ssl_ctx.verify_mode = ssl.CERT_NONE

# ─── Helpers ────────────────────────────────────────────────────────────────────

RESULTS = []

def request(method: str, path: str, body: Optional[dict] = None) -> Tuple[int, Any]:
    url = BASE_URL + path
    data = json.dumps(body).encode() if body else None
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "novigest-api-token": TOKEN
    }
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, context=ssl_ctx, timeout=15) as resp:
            raw = resp.read()
            try:
                return resp.status, json.loads(raw)
            except Exception:
                return resp.status, raw.decode(errors="replace")
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw.decode(errors="replace")
    except Exception as exc:
        return 0, str(exc)

def run_test(name: str, method: str, path: str, body: Optional[dict] = None) -> dict:
    print(f"\n{'='*60}")
    print(f"🔹 {name}")
    print(f"   {method} {BASE_URL}{path}")
    if body:
        print(f"   Body: {json.dumps(body, ensure_ascii=False)[:300]}")

    status, body_resp = request(method, path, body)
    ok = (200 <= status < 300)

    icon = "✅" if ok else "❌"
    print(f"   {icon} Status: {status}")
    
    if isinstance(body_resp, (dict, list)):
        preview = json.dumps(body_resp, ensure_ascii=False, indent=2)
    else:
        preview = str(body_resp)
        
    print(f"   Resposta: {preview[:1000]}")

    result = {
        "test": name,
        "method": method,
        "path": path,
        "status": status,
        "ok": ok,
        "response": preview
    }
    RESULTS.append(result)
    return result

# ─── Testes de Pacientes ────────────────────────────────────────────────────────

def main():
    print("🚀 Iniciando testes – API NoviGest v6 - Endpoint de Pacientes")
    print(f"   Base URL     : {BASE_URL}")
    print(f"   Token        : {TOKEN[:20]}…")

    timestamp = int(time.time())
    
    # 1. POST /pacientes/criar
    novo_paciente_body = {
        "nome": f"Teste Paciente {timestamp}",
        "dataNascimento": "1990-05-15",
        "nacionalidade": "PRT",
        "nif": "227621425",
        "sns": "1000002555878",
        "morada": "Rua de Teste, 123",
        "codPostal1": "4470",
        "codPostal2": "077",
        "localidade": "Maia",
        "telemovel": "912345678",
        "telefone": "221234567",
        "emergencia": "919999999",
        "outro": "219876543",
        "email": "teste.api@tactis.pt",
        "entidadePrincipal": 1,
        "beneficiario": "benef"
    }
    res_create = run_test("Criar Paciente", "POST", "/pacientes/criar", novo_paciente_body)
    
    paciente_id = None
    if res_create["ok"]:
        try:
            resp_json = json.loads(res_create["response"])
            if isinstance(resp_json, dict) and "id" in resp_json:
                paciente_id = resp_json["id"]
            elif isinstance(resp_json, list) and len(resp_json) > 0 and "id" in resp_json[0]:
                paciente_id = resp_json[0]["id"]
            elif isinstance(resp_json, dict) and "data" in resp_json and "id" in resp_json["data"]:
                # Caso venha num wrapper
                paciente_id = resp_json["data"]["id"]
            elif isinstance(resp_json, dict) and "pacienteId" in resp_json:
                paciente_id = resp_json["pacienteId"]
            
        except Exception as e:
            print(f"   ⚠️ Nao foi possivel extrair o ID do paciente da resposta: {e}")

    # 2. PUT /pacientes/editar
    if paciente_id:
        editar_body = {
            "telemovel": "911111111",
            "email": "editado.api@tactis.pt"
        }
        run_test(f"Editar Paciente", "PUT", f"/pacientes/editar?pacienteId={paciente_id}", editar_body)
    else:
        # Se não conseguimos ID, tentamos editar o ID 1 por fallback (pode falhar)
        print("\n   ⚠️ ID do paciente recém-criado não extraído. Usando ID=125 como fallback para teste de edição.")
        editar_body = {
            "telemovel": "911111111"
        }
        run_test(f"Editar Paciente (Fallback ID 125)", "PUT", f"/pacientes/editar?pacienteId=125", editar_body)

    # 3. GET /pacientes/pesquisa?pacienteId={id}
    id_to_search = paciente_id if paciente_id else 125
    run_test("Pesquisa Paciente por ID", "GET", f"/pacientes/pesquisa?pacienteId={id_to_search}")

    # 4. GET /pacientes/pesquisa?contacto={contacto}
    run_test("Pesquisa Paciente por Contacto", "GET", f"/pacientes/pesquisa?contacto=912345678")
    
    # 5. GET /pacientes/pesquisa?nif={nif}
    run_test("Pesquisa Paciente por NIF", "GET", f"/pacientes/pesquisa?nif=227621425")
    
    # ─── Sumário
    passed = sum(1 for r in RESULTS if r["ok"])
    total = len(RESULTS)
    print(f"\n{'='*60}")
    print(f"📊 RESULTADO: {passed}/{total} testes passaram")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
