from __future__ import annotations
from . import shared as shared

# Ingredientes exclusivos EcoBov (por kg)
ECOBOV_INGREDIENTES = [
    ("3_NOP",            "80",  "mg/kg"),
    ("ALGA_VERMELHA",    "5",   "g/kg"),
    ("QUEBRACHO_MIMOSA", "10",  "g/kg"),
    ("AMIDO",            "300", "g/kg"),
]

# Ordem de exibição desejada (igual ao seu exemplo)
ORDERED_FIELDS = [
    "CALCIO_MAX",
    "CALCIO_MIN",
    "COBALTO_MIN",
    "COBRE_MIN",
    "ZINCO_MIN",
    "EXTRATO_ETEREO_MIN",
    "FERRO_MIN",
    "FLUOR_MIN",
    "FOSF_MIN",
    "IODO_MIN",
    "MANGANES_MIN",
    "SELENIO_MIN",
    "FIBRA_MAX",
    "UMIDADE_MAX",
    "MATERIA_MINERAL_MAX",
    "PROT_BRUTA_MIN",
    "VITAMINA_A",
    "VITAMINA_B12",
    "VITAMINA_D3",
    "VITAMINA_E",
    "NIACINA_MIN",
]

# Unidades por nutriente (conforme seu layout)
UNITS = {
    "CALCIO_MAX":           "g/kg",
    "CALCIO_MIN":           "g/kg",
    "COBALTO_MIN":          "mg/kg",
    "COBRE_MIN":            "mg/kg",
    "ZINCO_MIN":            "mg/kg",
    "EXTRATO_ETEREO_MIN":   "g/kg",
    "FERRO_MIN":            "g/kg",
    "FLUOR_MIN":            "g/kg",
    "FOSF_MIN":             "g/kg",
    "IODO_MIN":             "mg/kg",
    "MANGANES_MIN":         "mg/kg",
    "SELENIO_MIN":          "mg/kg",
    "FIBRA_MAX":            "g/kg",
    "UMIDADE_MAX":          "g/kg",
    "MATERIA_MINERAL_MAX":  "g/kg",
    "PROT_BRUTA_MIN":       "g/kg",
    "VITAMINA_A":           "UI/kg",
    "VITAMINA_B12":         "mcg/kg",
    "VITAMINA_D3":          "UI/kg",
    "VITAMINA_E":           "mg/kg",
    "NIACINA_MIN":          "mg/kg",
}

# Aliases (se em algum momento vier com outra grafia)
ALIASES = {
    "NIACINA_MIN": ["NIANCIA_MIN"],
    # se algum campo no seu banco tiver outro nome, acrescente aqui
}

def _get_val(row: dict, upper_key: str):
    """Obtém valor do dict (row) em lower-case, considerando aliases (upper)."""
    k = upper_key.lower()
    if k in row and row[k] is not None:
        return float(row[k])
    for alias in ALIASES.get(upper_key, []):
        al = alias.lower()
        if al in row and row[al] is not None:
            return float(row[al])
    return None

def _media_coluna(upper_key: str) -> float:
    vals = []
    for r in shared.RACAO:
        v = _get_val(r, upper_key)
        if v is not None:
            vals.append(v)
    return round(sum(vals) / len(vals), 2) if vals else 0.00

def calcular_formula_ecobov() -> dict:
    """Calcula a 'fórmula EcoBov' pela média das colunas nutricionais da BASE_RACAO_GADO."""
    nutrientes = {}
    for col_up in ORDERED_FIELDS:
        nutrientes[col_up] = _media_coluna(col_up)

    return {
        "RACAO": "EcoBov",
        "INGREDIENTES_ECOBOV": [
            {"NOME": n, "VALOR": v, "UNID": u} for (n, v, u) in ECOBOV_INGREDIENTES
        ],
        "NUTRIENTES_MEDIA": nutrientes,
    }

def montar_tabela_formula(formula: dict) -> str:
    """Tabela para console/TXT: ingredientes exclusivos primeiro, depois os nutrientes (média) com UNID."""
    def fmt(v) -> str:
        """Formata: 12.00 -> '12', 12.80 -> '12.80', 9.48 -> '9.48'."""
        try:
            f = float(v)
        except (TypeError, ValueError):
            return str(v)
        s = f"{f:.2f}"
        return s[:-3] if s.endswith(".00") else s

    headers = ["INGREDIENTE / NUTRIENTE", "VALOR", "UNID."]
    rows = []

    # Ingredientes exclusivos primeiro
    for ing in formula["INGREDIENTES_ECOBOV"]:
        rows.append([ing["NOME"], fmt(ing["VALOR"]), ing["UNID"]])

    # Nutrientes: segue a ordem pedida e aplica unidade
    for key in ORDERED_FIELDS:
        val = formula["NUTRIENTES_MEDIA"].get(key, 0.0)
        uni = UNITS.get(key, "")
        rows.append([key, fmt(val), uni])

    #titulo = "꧖EcoBov — Fórmula média (por kg)"
    titulo = "  Ração ꧖EcoBov 𓄃  Tabela nutricional por Kg  "
    tabela = shared.render_table(headers, rows, aligns=["left", "right", "left"])
    return "\n" + titulo + "\n" + tabela
