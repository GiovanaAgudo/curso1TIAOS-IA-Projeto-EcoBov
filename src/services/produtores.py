from __future__ import annotations
from . import shared as shared

def _normaliza(s: str) -> str:
    return (s or "").strip().lower()

def consultar_id_por_nome_fantasia(nome_parcial: str) -> list[dict]:
    alvo = _normaliza(nome_parcial)
    resultados: list[dict] = []

    # fonte: PROD_GADO
    for row in shared.PROD_GADO:
        nome = row.get("nome_fantasia") or ""
        if _normaliza(nome).find(alvo) >= 0:
            resultados.append({
                "NOME_FANTASIA": nome,
                "ID_PRODUTOR": int(row.get("id_produtor")),
            })

    txt_path  = shared.DATA_DIR / "menu1_busca_por_nome.txt"
    json_path = shared.DATA_DIR / "menu1_busca_por_nome.json"

    if resultados:
        # tabela apenas com os encontrados
        headers = ["NOME_FANTASIA", "ID_PRODUTOR"]
        rows = [[r["NOME_FANTASIA"], r["ID_PRODUTOR"]] for r in resultados]
        tabela = shared.render_table(headers, rows)

        shared.salvar_txt(txt_path, [tabela])
        shared.salvar_json(json_path, {
            "termo": nome_parcial,
            "resultados": resultados,
            "fallback_lista_completa": None
        })
    else:
        # monta a lista completa como fallback
        headers = ["NOME_FANTASIA", "ID_PRODUTOR"]
        lista_completa = [
            {"NOME_FANTASIA": r["nome_fantasia"], "ID_PRODUTOR": int(r["id_produtor"])}
            for r in shared.PROD_GADO
        ]
        rows = [[r["NOME_FANTASIA"], r["ID_PRODUTOR"]] for r in lista_completa]
        tabela_completa = shared.render_table(headers, rows)

        # TXT: mensagem + tabela completa
        shared.salvar_txt(txt_path, [
            f"Sem resultados para '{nome_parcial}'.",
            "",
            tabela_completa
        ])
        # JSON: termo, resultados vazios e fallback com a lista completa
        shared.salvar_json(json_path, {
            "termo": nome_parcial,
            "resultados": [],
            "fallback_lista_completa": lista_completa
        })

    return resultados
def consultar_dados_produtor(id_produtor: int) -> dict | None:
    base = next((r for r in shared.PROD_GADO if int(r.get("id_produtor")) == id_produtor), None)
    if base is None:
        return None
    return {
        "NOME_FANTASIA":      base.get("nome_fantasia"),
        "ID_PRODUTOR":        int(base.get("id_produtor")),
        "CABECAS_GADO":       int(base.get("cabecas_gado") or 0),
        "T_RACAO_MENSAL":     float(base.get("t_racao_mensal") or 0.0),
        "T_RACAO_ANUAL":      float(base.get("t_racao_anual") or 0.0),
        "GASTO_MENSAL_RACAO": float(base.get("gasto_mensal_racao") or 0.0),
        "GASTO_ANUAL_RACAO":  float(base.get("gasto_anual_racao") or 0.0),
    }

def montar_cartao_dados_produtor(res: dict) -> str:
    linhas = [
        ("ID_PRODUTOR",        str(res["ID_PRODUTOR"])),
        ("CABECAS DE GADO",    shared.br_int(res["CABECAS_GADO"])),
        ("T_RACAO_MENSAL",     shared.br_ton(res["T_RACAO_MENSAL"])),
        ("T_RACAO_ANUAL",      shared.br_ton(res["T_RACAO_ANUAL"])),
        ("GASTO MENSAL RACAO", shared.br_moeda(res["GASTO_MENSAL_RACAO"])),
        ("GASTO ANUAL RACAO",  shared.br_moeda(res["GASTO_ANUAL_RACAO"])),
    ]
    titulo = f"Produtor: {res['NOME_FANTASIA']}"
    return shared.render_kv_box(titulo, linhas)