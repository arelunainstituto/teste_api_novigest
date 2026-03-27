# Resultados dos Testes – API NoviGest v6

**Data de execução:** 2026-03-10 10:49:11  
**Base URL:** `https://tactiscloud.no-ip.net:31506/novigest-api`  
**Token:** `userId=13563, integracao=GENERICA, versao=FULL, data=2026-03-04 10:49`  
**Header de autenticação:** `novigest-api-token`  
**Resultado:** 3/15 testes passaram

## Descobertas Importantes

| # | Descoberta |
|---|-----------|
| 1 | O header correto é `novigest-api-token: <JWT>` (não `Authorization: Bearer`) |
| 2 | O token tem integração `GENERICA` — alguns endpoints requerem integração específica |
| 3 | `/clinicas` funciona sem parâmetros |
| 4 | `/medicos` requer o parâmetro `clinicaId` obrigatoriamente |
| 5 | `NG009 Operação não permitida` → permissão não configurada no servidor para esta integração |

## Detalhes dos Testes

| # | Teste | Método | Endpoint | Status HTTP | Resultado |
|---|-------|--------|----------|-------------|-----------|
| 1 | Ping ao servidor | `GET` | `/ping` | 400 | ❌ |
| 2 | Status/Health-check da API | `GET` | `/status` | 400 | ❌ |
| 3 | Listar clínicas | `GET` | `/clinicas` | 200 | ✅ |
| 4 | Listar médicos sem parâmetros (erro esperado) | `GET` | `/medicos` | 400 | ✅ |
| 5 | Listar médicos da clínica 3 | `GET` | `/medicos?clinicaId=3` | 200 | ✅ |
| 6 | Listar especialidades | `GET` | `/especialidades` | 400 | ❌ |
| 7 | Listar entidades | `GET` | `/entidades` | 400 | ❌ |
| 8 | Listar atos | `GET` | `/atos` | 400 | ❌ |
| 9 | Listar atos e médicos | `GET` | `/atos/medicos` | 400 | ❌ |
| 10 | Listar vagas disponíveis | `GET` | `/vagas?dataInicio=2026-03-12&dataFim=2026-03-24&clinicaId=3` | 400 | ❌ |
| 11 | Listar consultas por período | `GET` | `/consultas?dataInicio=2026-03-03&dataFim=2026-03-10&clinicaId=3` | 400 | ❌ |
| 12 | Listar aniversariantes | `GET` | `/aniversariantes?dataInicio=2026-03-10&dataFim=2026-03-10` | 400 | ❌ |
| 13 | Pesquisar paciente por contacto (919000000) | `GET` | `/pacientes?contacto=919000000` | 400 | ❌ |
| 14 | Pesquisar paciente por ID (1) | `GET` | `/pacientes?pacienteId=1` | 400 | ❌ |
| 15 | Listar consultas do paciente 1 | `GET` | `/consultas?pacienteId=1` | 400 | ❌ |

## Respostas Completas

### Ping ao servidor

> NG009 esperado se permissão não configurada para integração GENERICA

```json
{
  "status": 400,
  "codigo": "NG009",
  "message": "Operação não permitida.",
  "timestamp": "2026-03-10T10:49:11.129"
}
```

### Status/Health-check da API

> NG009 esperado se permissão não configurada para integração GENERICA

```json
{
  "status": 400,
  "codigo": "NG009",
  "message": "Operação não permitida.",
  "timestamp": "2026-03-10T10:49:11.195"
}
```

### Listar clínicas

> Endpoint principal – funciona com integração GENERICA

```json
[
  {
    "id": 3,
    "nome": "IAL",
    "morada": "RUA FARIA DE GUIMARÃES, 450 ",
    "localidade": "PORTO",
    "codPostal1": "4000",
    "codPostal2": "250",
    "telefone": "",
    "telemovel": "",
    "email": "",
    "coordenadas": "",
    "googlePlaceId": "",
    "geralMarcacao": false,
    "geralPedido": false
  },
  {
    "id": 1,
    "nome": "Instituto Areluna",
    "morada": "RUA JULIO DINIS, 194 R/C",
    "localidade": "PORTO ",
    "codPostal1": "4050",
    "codPostal2": "024",
    "telefone": "220430090",
    "telemovel": "",
    "email": "",
    "coordenadas": "",
    "googlePlaceId": "",
    "geralMarcacao": false,
    "geralPedido": false
  }
]
```

### Listar médicos sem parâmetros (erro esperado)

> NG008: clinicaId é obrigatório

```json
{
  "status": 400,
  "codigo": "NG008",
  "message": "Parâmetro(s) clinicaId, medicoId, atoId, especialidadeId ou contacto necessário(s)",
  "timestamp": "2026-03-10T10:49:11.336"
}
```

### Listar médicos da clínica 3

> Corpo clínico visível na API

```json
[
  {
    "id": 79,
    "nome": "ANA BEATRIZ",
    "tituloNome": "ANA BEATRIZ",
    "email": "",
    "telefone": "",
    "telemovel": "",
    "ativo": true,
    "especialidade": {
      "id": 1,
      "nome": "Medicina Dentária"
    },
    "marcacao": {
      "aceitaPedido": true,
      "aceitaMarcacao": true
    },
    "reagendar": {
      "aceitaPedido": true,
      "aceitaMarcacao": true
    },
    "desmarcar": {
      "aceitaPedido": true,
      "aceitaMarcacao": true
    }
  },
  {
    "id": 66,
    "nome": "ANALYCE SILVA",
    "tituloNome": "ANALYCE SILVA",
    "email": "",
    "telefone": "",
    "telemovel": "",
    "ativo": true,
    "especialidade": {
      "id": 1,
      "nome": "Medicina Dentária"
    },
    "marcacao": {
      "aceitaPedido": true,
      "aceitaMarcacao": true
```

### Listar especialidades

> NG009 se não permitido para integração GENERICA

```json
{
  "status": 400,
  "codigo": "NG009",
  "message": "Operação não permitida.",
  "timestamp": "2026-03-10T10:49:11.468"
}
```

### Listar entidades

> NG009 se não permitido para integração GENERICA

```json
{
  "status": 400,
  "codigo": "NG009",
  "message": "Operação não permitida.",
  "timestamp": "2026-03-10T10:49:11.528"
}
```

### Listar atos

> NG009 se não permitido para integração GENERICA

```json
{
  "status": 400,
  "codigo": "NG009",
  "message": "Operação não permitida.",
  "timestamp": "2026-03-10T10:49:11.595"
}
```

### Listar atos e médicos

> NG009 se não permitido para integração GENERICA

```json
{
  "status": 400,
  "codigo": "NG009",
  "message": "Operação não permitida.",
  "timestamp": "2026-03-10T10:49:11.639"
}
```

### Listar vagas disponíveis

> Período: 2026-03-12 → 2026-03-24. NG009 se não permitido.

```json
{
  "status": 400,
  "codigo": "NG009",
  "message": "Operação não permitida.",
  "timestamp": "2026-03-10T10:49:11.677"
}
```

### Listar consultas por período

> Período: 2026-03-03 → 2026-03-10. NG009 se não permitido.

```json
{
  "status": 400,
  "codigo": "NG009",
  "message": "Operação não permitida.",
  "timestamp": "2026-03-10T10:49:11.737"
}
```

### Listar aniversariantes

> NG009 se não permitido para integração GENERICA

```json
{
  "status": 400,
  "codigo": "NG009",
  "message": "Operação não permitida.",
  "timestamp": "2026-03-10T10:49:11.801"
}
```

### Pesquisar paciente por contacto (919000000)

> NG009 se não permitido para integração GENERICA

```json
{
  "status": 400,
  "codigo": "NG009",
  "message": "Operação não permitida.",
  "timestamp": "2026-03-10T10:49:11.852"
}
```

### Pesquisar paciente por ID (1)

> NG009 se não permitido para integração GENERICA

```json
{
  "status": 400,
  "codigo": "NG009",
  "message": "Operação não permitida.",
  "timestamp": "2026-03-10T10:49:11.890"
}
```

### Listar consultas do paciente 1

> NG009 se não permitido para integração GENERICA

```json
{
  "status": 400,
  "codigo": "NG009",
  "message": "Operação não permitida.",
  "timestamp": "2026-03-10T10:49:11.944"
}
```
