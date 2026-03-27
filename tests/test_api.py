"""
Testes da API NoviGest v6
Base URL: https://tactiscloud.no-ip.net:31506/novigest-api/
Documentação: https://documenter.getpostman.com/view/5386377/2sBXVeEs4j

NOTAS DE DESCOBERTA:
- Header de autenticação: "novigest-api-token: <token>"  (NÃO é "Authorization: Bearer")
- Token tipo JWT com integração "GENERICA" e versão "FULL"
- Endpoints com permissão (NG009) dependem do tipo de integração configurado no servidor
- /clinicas: OK sem filtros
- /medicos: REQUER clinicaId como parâmetro obrigatório
- /ping, /status, /especialidades, /atos, /vagas, /consultas, /pacientes: requerem
  permissões adicionais no servidor (NG009 "Operação não permitida")
"""

import os
import json
import datetime
import urllib.request
import urllib.error
import ssl
from typing import Optional, Tuple, Any

# ─── Configuração ───────────────────────────────────────────────────────────────

BASE_URL = "https://tactiscloud.no-ip.net:31506/novigest-api"

# Lê token do .env (formato: NOVIGEST-API-TOKEN = <valor>)
def load_token():
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line.startswith("NOVIGEST-API-TOKEN"):
                return line.split("=", 1)[1].strip()
    raise RuntimeError("Token não encontrado no .env")

TOKEN = load_token()

# Descodifica o JWT (sem verificação de assinatura) para ver claims
def decode_jwt_payload(token: str) -> dict:
    import base64
    parts = token.split(".")
    if len(parts) != 3:
        return {}
    payload = parts[1] + "=="  # padding
    try:
        return json.loads(base64.urlsafe_b64decode(payload))
    except Exception:
        return {}

JWT_CLAIMS = decode_jwt_payload(TOKEN)

# SSL context – servidor de testes usa certificado auto-assinado  # noqa: S501
ssl_ctx = ssl.create_default_context()
ssl_ctx.check_hostname = False   # noqa: S501
ssl_ctx.verify_mode = ssl.CERT_NONE  # noqa: S501

# ─── Helpers ────────────────────────────────────────────────────────────────────

RESULTS = []

def request(method: str, path: str, body: Optional[dict] = None, auth: bool = True) -> Tuple[int, Any]:
    """Executa um pedido HTTP e devolve (status_code, json_body)."""
    url = BASE_URL + path
    data = json.dumps(body).encode() if body else None
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if auth:
        headers["novigest-api-token"] = TOKEN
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


def run_test(name: str, method: str, path: str, body: Optional[dict] = None,
             auth: bool = True, expected_status: Optional[int] = None,
             notes: str = "") -> dict:
    """Executa um teste, imprime e grava o resultado."""
    print(f"\n{'='*60}")
    print(f"🔹 {name}")
    print(f"   {method} {BASE_URL}{path}")
    if body:
        print(f"   Body: {json.dumps(body, ensure_ascii=False)[:200]}")

    status, body_resp = request(method, path, body, auth)
    ok = (status == expected_status) if expected_status else (200 <= status < 300)

    icon = "✅" if ok else "❌"
    print(f"   {icon} Status: {status}")
    if isinstance(body_resp, (dict, list)):
        preview = json.dumps(body_resp, ensure_ascii=False, indent=2)[:800]
    else:
        preview = str(body_resp)[:800]
    print(f"   Resposta: {preview[:300]}")
    if notes:
        print(f"   ℹ️  {notes}")

    result = {
        "test": name,
        "method": method,
        "path": path,
        "status": status,
        "ok": ok,
        "response_preview": preview,
        "notes": notes,
    }
    RESULTS.append(result)
    return result


# ─── Testes ─────────────────────────────────────────────────────────────────────

def test_ping():
    """Teste de ping ao servidor (com token – servidor requer auth em todos os endpoints)."""
    run_test(
        name="Ping ao servidor",
        method="GET",
        path="/ping",
        auth=True,
        notes="NG009 esperado se permissão não configurada para integração GENERICA"
    )

def test_api_status():
    """Teste de health-check da API."""
    run_test(
        name="Status/Health-check da API",
        method="GET",
        path="/status",
        auth=True,
        notes="NG009 esperado se permissão não configurada para integração GENERICA"
    )

def test_clinicas() -> dict:
    """Lista as clínicas configuradas."""
    return run_test(
        name="Listar clínicas",
        method="GET",
        path="/clinicas",
        notes="Endpoint principal – funciona com integração GENERICA"
    )

def test_medicos_sem_params():
    """Lista médicos sem filtro (espera erro NG008 – parâmetros obrigatórios)."""
    run_test(
        name="Listar médicos sem parâmetros (erro esperado)",
        method="GET",
        path="/medicos",
        expected_status=400,
        notes="NG008: clinicaId é obrigatório"
    )

def test_medicos_com_clinica(clinica_id: int):
    """Lista médicos de uma clínica."""
    return run_test(
        name=f"Listar médicos da clínica {clinica_id}",
        method="GET",
        path=f"/medicos?clinicaId={clinica_id}",
        notes="Corpo clínico visível na API"
    )

def test_medico_por_id(medico_id: int):
    """Pesquisa médico por ID."""
    run_test(
        name=f"Pesquisar médico por ID ({medico_id})",
        method="GET",
        path=f"/medicos?medicoId={medico_id}",
    )

def test_especialidades():
    """Lista especialidades ativas."""
    run_test(
        name="Listar especialidades",
        method="GET",
        path="/especialidades",
        notes="NG009 se não permitido para integração GENERICA"
    )

def test_atos():
    """Lista atos disponíveis."""
    run_test(
        name="Listar atos",
        method="GET",
        path="/atos",
        notes="NG009 se não permitido para integração GENERICA"
    )

def test_atos_medicos():
    """Lista todos os atos e respetivos médicos."""
    run_test(
        name="Listar atos e médicos",
        method="GET",
        path="/atos/medicos",
        notes="NG009 se não permitido para integração GENERICA"
    )

def test_entidades():
    """Lista entidades ativas (Seguradoras, SNS, etc.)."""
    run_test(
        name="Listar entidades",
        method="GET",
        path="/entidades",
        notes="NG009 se não permitido para integração GENERICA"
    )

def test_vagas_disponiveis(clinica_id: Optional[int] = None):
    """Lista vagas disponíveis numa faixa de datas."""
    today = datetime.date.today()
    data_inicio = (today + datetime.timedelta(days=2)).isoformat()
    data_fim = (today + datetime.timedelta(days=14)).isoformat()
    path = f"/vagas?dataInicio={data_inicio}&dataFim={data_fim}"
    if clinica_id:
        path += f"&clinicaId={clinica_id}"
    run_test(
        name="Listar vagas disponíveis",
        method="GET",
        path=path,
        notes=f"Período: {data_inicio} → {data_fim}. NG009 se não permitido."
    )

def test_pedido_marcacao(clinica_id: int, medico_id: int):
    """Cria um pedido de marcação (não altera agenda – cria tarefa)."""
    body = {
        "clinicaId": clinica_id,
        "medicoId": medico_id,
        "dadosPaciente": "Nome: Teste API | Contacto: 919000000 | Email: teste@areluna.pt",
        "notas": "Pedido criado via teste da API NoviGest"
    }
    run_test(
        name="Criar pedido de marcação",
        method="POST",
        path="/pedidos",
        body=body,
        notes="Cria tarefa API_MARC_PEDIDO, não altera agenda"
    )

def test_pesquisar_paciente_por_contacto(contacto: str):
    """Pesquisa um paciente por número de contacto."""
    run_test(
        name=f"Pesquisar paciente por contacto ({contacto})",
        method="GET",
        path=f"/pacientes?contacto={contacto}",
        notes="NG009 se não permitido para integração GENERICA"
    )

def test_pesquisar_paciente_por_id(paciente_id: int):
    """Pesquisa um paciente por ID."""
    run_test(
        name=f"Pesquisar paciente por ID ({paciente_id})",
        method="GET",
        path=f"/pacientes?pacienteId={paciente_id}",
        notes="NG009 se não permitido para integração GENERICA"
    )

def test_consultas_paciente(paciente_id: int):
    """Lista consultas de um paciente."""
    run_test(
        name=f"Listar consultas do paciente {paciente_id}",
        method="GET",
        path=f"/consultas?pacienteId={paciente_id}",
        notes="NG009 se não permitido para integração GENERICA"
    )

def test_consultas_periodo(clinica_id: Optional[int] = None):
    """Lista consultas num período (últimos 7 dias)."""
    today = datetime.date.today()
    data_inicio = (today - datetime.timedelta(days=7)).isoformat()
    data_fim = today.isoformat()
    path = f"/consultas?dataInicio={data_inicio}&dataFim={data_fim}"
    if clinica_id:
        path += f"&clinicaId={clinica_id}"
    run_test(
        name="Listar consultas por período",
        method="GET",
        path=path,
        notes=f"Período: {data_inicio} → {data_fim}. NG009 se não permitido."
    )

def test_aniversariantes():
    """Lista pacientes que fazem aniversário hoje."""
    today = datetime.date.today()
    run_test(
        name="Listar aniversariantes",
        method="GET",
        path=f"/aniversariantes?dataInicio={today.isoformat()}&dataFim={today.isoformat()}",
        notes="NG009 se não permitido para integração GENERICA"
    )

# ─── Relatório final ────────────────────────────────────────────────────────────

def print_summary() -> Tuple[int, int]:
    passed = sum(1 for r in RESULTS if r["ok"])
    total = len(RESULTS)
    print(f"\n{'='*60}")
    print(f"📊 RESULTADO: {passed}/{total} testes passaram")
    print(f"{'='*60}")
    for r in RESULTS:
        icon = "✅" if r["ok"] else "❌"
        print(f"  {icon} [{r['status']}] {r['test']}")
    return passed, total


def save_report(passed: int, total: int):
    report_path = os.path.join(os.path.dirname(__file__), "resultados_testes.md")
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Resumo do token JWT
    token_info = (
        f"userId={JWT_CLAIMS.get('userId')}, "
        f"integracao={JWT_CLAIMS.get('integracao')}, "
        f"versao={JWT_CLAIMS.get('versao')}, "
        f"data={JWT_CLAIMS.get('data')}"
    )

    lines = [
        "# Resultados dos Testes – API NoviGest v6",
        "",
        f"**Data de execução:** {now}  ",
        f"**Base URL:** `{BASE_URL}`  ",
        f"**Token:** `{token_info}`  ",
        f"**Header de autenticação:** `novigest-api-token`  ",
        f"**Resultado:** {passed}/{total} testes passaram",
        "",
        "## Descobertas Importantes",
        "",
        "| # | Descoberta |",
        "|---|-----------|",
        "| 1 | O header correto é `novigest-api-token: <JWT>` (não `Authorization: Bearer`) |",
        "| 2 | O token tem integração `GENERICA` — alguns endpoints requerem integração específica |",
        "| 3 | `/clinicas` funciona sem parâmetros |",
        "| 4 | `/medicos` requer o parâmetro `clinicaId` obrigatoriamente |",
        "| 5 | `NG009 Operação não permitida` → permissão não configurada no servidor para esta integração |",
        "",
        "## Detalhes dos Testes",
        "",
        "| # | Teste | Método | Endpoint | Status HTTP | Resultado |",
        "|---|-------|--------|----------|-------------|-----------|",
    ]
    for i, r in enumerate(RESULTS, 1):
        icon = "✅" if r["ok"] else "❌"
        lines.append(
            f"| {i} | {r['test']} | `{r['method']}` | `{r['path']}` | {r['status']} | {icon} |"
        )

    lines += [
        "",
        "## Respostas Completas",
        "",
    ]
    for r in RESULTS:
        lines += [
            f"### {r['test']}",
            "",
        ]
        if r.get("notes"):
            lines.append(f"> {r['notes']}")
            lines.append("")
        lines += [
            "```json",
            r["response_preview"],
            "```",
            "",
        ]

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"\n📄 Relatório guardado em: {report_path}")


# ─── Main ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("🚀 Iniciando testes – API NoviGest v6")
    print(f"   Base URL     : {BASE_URL}")
    print(f"   Token (JWT)  : {TOKEN[:40]}…")
    print(f"   Claims JWT   : userId={JWT_CLAIMS.get('userId')} | "
          f"integracao={JWT_CLAIMS.get('integracao')} | versao={JWT_CLAIMS.get('versao')}")

    # 1. Ping e health-check
    test_ping()
    test_api_status()

    # 2. Clínicas (endpoint principal, sempre disponível)
    clinicas_result = test_clinicas()

    # Extrai IDs das clínicas da resposta
    clinica_ids = []
    if clinicas_result and clinicas_result.get("ok"):
        try:
            body = json.loads(clinicas_result["response_preview"])
            if isinstance(body, list):
                clinica_ids = [c.get("id") for c in body if c.get("id")]
            elif isinstance(body, dict):
                items = body.get("data") or body.get("clinicas") or []
                clinica_ids = [c.get("id") for c in items if c.get("id")]
        except Exception:
            pass
    clinica_id = clinica_ids[0] if clinica_ids else None

    # 3. Médicos
    test_medicos_sem_params()
    medicos_result = None
    if clinica_id:
        medicos_result = test_medicos_com_clinica(clinica_id)

    # Extrai primeiro médico para testes subsequentes
    medico_id = None
    if medicos_result and medicos_result.get("ok"):
        try:
            body = json.loads(medicos_result["response_preview"])
            if isinstance(body, list) and body:
                medico_id = body[0].get("id")
        except Exception:
            pass
    if medico_id:
        test_medico_por_id(medico_id)

    # 4. Dados de referência
    test_especialidades()
    test_entidades()
    test_atos()
    test_atos_medicos()

    # 5. Agenda / vagas
    test_vagas_disponiveis(clinica_id)

    # 6. Consultas por período
    test_consultas_periodo(clinica_id)

    # 7. Aniversariantes
    test_aniversariantes()

    # 8. Pacientes
    test_pesquisar_paciente_por_contacto("919000000")
    test_pesquisar_paciente_por_id(1)
    test_consultas_paciente(1)

    # 9. Pedido de marcação (endpoint POST)
    if clinica_id and medico_id:
        test_pedido_marcacao(clinica_id, medico_id)

    # ─── Sumário
    passed, total = print_summary()
    save_report(passed, total)
