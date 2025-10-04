# src/services/emissoes.py
from __future__ import annotations
from . import shared as shared

FATOR_CH4_KG_ANO_POR_CABECA = 50.0  # 1 cabeça ≈ 50 kg CH4/ano

def calcular_emissao_ch4_anual_detalhado(id_produtor: int) -> dict | None:
    pid = int(id_produtor)

    # 1) Tenta pelo índice
    row = shared.IDX_PRODUTOR.get(pid)

    # 2) Fallback
    if row is None:
        row = next((r for r in shared.MEM_TABELA if int(r.get("id_produtor", -1)) == pid), None)
        if row is None:
            return None

    cabecas = int(row.get("cabecas", 0))
    ch4_kg_ano = cabecas * FATOR_CH4_KG_ANO_POR_CABECA
    ch4_ton_ano = ch4_kg_ano / 1000.0

    return {
        "NOME_FANTASIA":     row.get("nome_fantasia", ""),
        "ID_PRODUTOR":       pid,
        "CABECAS_GADO":      cabecas,
        "T_RACAO_ANUAL":     float(row.get("t_racao_anual") or 0.0),
        "GASTO_ANUAL_RACAO": float(row.get("gasto_anual_racao") or 0.0),
        "RACAO_GADO_ID":     int(row.get("racao_id") or 0),
        "NOME_RACAO":        row.get("nome_racao", ""),
        "ch4_kg_ano":        ch4_kg_ano,
        "ch4_ton_ano":       ch4_ton_ano,
    }


def montar_cartao_emissao_detalhado(res: dict) -> str:
    linhas = [
        ("ID_PRODUTOR",         str(res["ID_PRODUTOR"])),
        ("NOME_RACAO",          res["NOME_RACAO"]),
        ("RACAO_GADO_ID",       str(res["RACAO_GADO_ID"])),
        ("CABEÇAS DE GADO",     shared.br_int(res["CABECAS_GADO"])),
        ("T_RACAO_ANUAL",       shared.br_ton(res["T_RACAO_ANUAL"])),
        ("GASTO ANUAL RAÇÃO",   shared.br_moeda(res["GASTO_ANUAL_RACAO"])),
        ("EMISSÃO CH4/ano",     shared.br_kg(res["ch4_kg_ano"])),
        ("EMISSÃO CH4/ano",     shared.br_ton(res["ch4_ton_ano"])),
    ]
    titulo = f"{res['NOME_FANTASIA']}: {res["ch4_ton_ano"]}T/ano de metano"
    return shared.render_kv_box(titulo, linhas)
