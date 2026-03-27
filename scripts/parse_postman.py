import json
import os

with open("postman_collection.json", "r") as f:
    data = json.load(f)

md = ["# Documentação da API NoviGest v6 - Resumo Completo\n", "Este documento contém o mapeamento completo dos endpoints, parâmetros, capacidades e limitações extraídos da documentação do Postman.\n"]

def get_params(request):
    params = []
    url = request.get("url", {})
    if isinstance(url, dict):
        query = url.get("query", [])
        for q in query:
            desc = q.get("description", "Sem descrição")
            if isinstance(desc, dict):
                 desc = desc.get("content", "Sem descrição")
            se_not_disabled = not q.get("disabled")
            req = "Obrigatório" if se_not_disabled else "Opcional"
            key = q.get("key", "Indefinido")
            params.append(f"- **`{key}`** ({req}): {desc}")
    return params

def get_body(request):
    body = request.get("body", {})
    if not body: return None
    mode = body.get("mode")
    if mode == "raw":
        return body.get("raw")
    elif mode == "formdata":
        formdata = body.get("formdata", [])
        return "FormData: " + ", ".join([f.get("key", "") for f in formdata])
    return None

def process_items(items, depth=2):
    for item in items:
        if "item" in item:
            md.append(f"\n{'#' * depth} Categoria: {item.get('name')}\n")
            if "description" in item:
                desc = item["description"]
                if isinstance(desc, dict): desc = desc.get("content", "")
                md.append(f"{desc}\n")
            process_items(item["item"], depth + 1)
        else:
            name = item.get("name", "Endpoint")
            req = item.get("request", {})
            method = req.get("method", "GET")
            
            url = req.get("url", {})
            if isinstance(url, dict):
                path = "/" + "/".join(url.get("path", []))
            elif isinstance(url, str):
                path = url
            else:
                path = "Desconhecido"
            
            md.append(f"\n{'#' * depth} {name}")
            md.append(f"**Método**: `{method}` | **Endpoint**: `{path}`\n")
            
            desc = req.get("description", "")
            if isinstance(desc, dict): desc = desc.get("content", "")
            if desc:
                md.append(f"**Descrição**: {desc}\n")
                
            params = get_params(req)
            if params:
                md.append("**Parâmetros de Query**:")
                md.extend(params)
                md.append("")
                
            body = get_body(req)
            if body:
                md.append("**Corpo da Pesquisa (Body)**:")
                md.append("```json\n" + body + "\n```\n")

process_items(data.get("item", []) + data.get("collection", {}).get("item", []))

with open("api_summary.md", "w") as f:
    f.write("\n".join(md))
print("Summary generated")
