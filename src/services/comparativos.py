from __future__ import annotations
from pathlib import Path
import math
from . import shared as shared

# Constantes de negócio
FATOR_CH4_KG_ANO_POR_CABECA = 50.0       # 1 cabeça ≈ 50 kg CH4/ano
CONSUMO_KG_MES_POR_CABECA   = 10.0       # 10 kg/mês por cabeça
REDUCAO_ECOBOV_PCT          = 50.0       # -50% CH4
ECOBOV_REF_FILE             = shared.DATA_DIR / "ecobov_referencia.json"

def _coletar_precos_kg() -> list[float]:
    """
    Coleta valores de kg disponíveis. Prioriza BASE_RACAO_GADO (shared.RACAO);
    se estiver vazia, usa os valores presentes na view MEM_TABELA.
    """
    precos: list[float] = []
    # 1) Tabela de ração
    if shared.RACAO:
        for r in shared.RACAO:
            try:
                v = float(r.get("valor_kg_racao") or 0)
                if v > 0:
                    precos.append(v)
            except Exception:
                pass

    # 2) Fallback
    if not precos and shared.MEM_TABELA:
        for r in shared.MEM_TABELA:
            try:
                v = float(r.get("valor_kg_racao") or 0)
                if v > 0:
                    precos.append(v)
            except Exception:
                pass

    return precos

def _valor_kg_ecobov_referencia() -> float:
    precos = _coletar_precos_kg()
    if not precos:
        return 0.0
    menor = min(precos)
    return float(math.ceil(menor))

def construir_e_persistir_ecobov_ref(produtor_cab: int) -> dict:
    cab = max(0, int(produtor_cab))
    valor_kg = _valor_kg_ecobov_referencia()

    consumo_anual_kg = cab * CONSUMO_KG_MES_POR_CABECA * 12.0
    gasto_anual_ecobov = consumo_anual_kg * valor_kg

    ch4_ton_ano_prod = (cab * FATOR_CH4_KG_ANO_POR_CABECA) / 1000.0
    ch4_ton_ano_ecobov = ch4_ton_ano_prod * (1.0 - REDUCAO_ECOBOV_PCT / 100.0)

    eco = {
        "LINHA": "ECOBOV_REF_MINPRICE",
        "VALOR_KG_ECOBOV": valor_kg,
        "GASTO_ANUAL_ECOBOV": gasto_anual_ecobov,
        "CH4_TON_ANO_ECOBOV": ch4_ton_ano_ecobov,
        "REDUCAO_PCT": REDUCAO_ECOBOV_PCT,
    }
    shared.salvar_json(ECOBOV_REF_FILE, eco)
    return eco

def calcular_comparativo_ecobov_media(id_produtor: int) -> dict | None:
    row = shared.IDX_PRODUTOR.get(id_produtor)
    if not row:
        return None

    # Dados do produtor
    nome           = row.get("nome_fantasia", "")
    cab            = int(row.get("cabecas") or 0)
    gasto_atual    = float(row.get("gasto_anual_racao") or 0.0)
    rid            = int(row.get("racao_id") or 0)
    nome_racao     = row.get("nome_racao", "")
    valor_kg_atual = float(row.get("valor_kg_racao") or 0.0)

    # Emissão atual (baseline)
    ch4_ton_ano_prod = (cab * FATOR_CH4_KG_ANO_POR_CABECA) / 1000.0

    # Linha EcoBov para o rebanho do produtor
    eco = construir_e_persistir_ecobov_ref(produtor_cab=cab)

    return {
        "NOME_FANTASIA": nome,
        "ID_PRODUTOR": id_produtor,
        "CABECAS_GADO": cab,

        "RACAO_ATUAL": {
            "RACAO_GADO_ID": rid,
            "NOME_RACAO": nome_racao,
            "VALOR_KG": valor_kg_atual,
            "GASTO_ANUAL": gasto_atual,
            "ch4_ton_ano": ch4_ton_ano_prod,
        },

        "ECOBOV_REF": eco,

        "DELTAS": {
            "economia_anual": max(gasto_atual - float(eco["GASTO_ANUAL_ECOBOV"]), 0.0),
            "abatimento_ch4_ton_ano": max(ch4_ton_ano_prod - float(eco["CH4_TON_ANO_ECOBOV"]), 0.0),
            "reducao_pct": float(eco["REDUCAO_PCT"]),
        },
    }

def render_comparativo_media(d: dict) -> str:
    titulo = f"Comparativo — {d['NOME_FANTASIA']} (ID {d['ID_PRODUTOR']})"
    headers = ["MÉTRICA", "ATUAL (Produtor)", "ECOBOV (médias)"]
    rows = [
        ["Cabeças de gado",              shared.br_int(d["CABECAS_GADO"]), "<==>"],
        ["Ração / Valor (R$/kg)",
         f"{d['RACAO_ATUAL']['NOME_RACAO']} / {shared.br_moeda(d['RACAO_ATUAL']['VALOR_KG'])}",
         f"EcoBov / {shared.br_moeda(d['ECOBOV_REF']['VALOR_KG_ECOBOV'])}"],
        ["Gasto anual (R$)",
         shared.br_moeda(d["RACAO_ATUAL"]["GASTO_ANUAL"]),
         shared.br_moeda(d["ECOBOV_REF"]["GASTO_ANUAL_ECOBOV"])],
        ["Emissão CH₄ (t/ano)",
         f"{d['RACAO_ATUAL']['ch4_ton_ano']:.2f}",
         f"{d['ECOBOV_REF']['CH4_TON_ANO_ECOBOV']:.2f}"],
    ]
    tabela = shared.render_table(headers, rows)

    vantagens = []
    if d["DELTAS"]["economia_anual"] > 0:
        vantagens.append(("Economia anual", shared.br_moeda(d["DELTAS"]["economia_anual"])))
    vantagens.append(("Abatimento CH₄", f"{d['DELTAS']['abatimento_ch4_ton_ano']:.2f} t/ano"))
    vantagens.append(("Redução aplicada", f"{int(d['DELTAS']['reducao_pct'])}%"))

    resumo = shared.render_kv_box("Vantagens EcoBov", vantagens, left_pad=1, right_pad=1)
    
    return "\n" + titulo + "\n" + tabela + "\n" + resumo
