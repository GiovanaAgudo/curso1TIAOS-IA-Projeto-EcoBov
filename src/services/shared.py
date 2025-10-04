from __future__ import annotations
import json
from pathlib import Path

# === diretório de dados ===
DATA_DIR = Path("data")
DATA_DIR.mkdir(parents=True, exist_ok=True)

# === tabelas cruas ===
AGRO: list[dict] = []
RACAO: list[dict] = []
PROD_GADO: list[dict] = []

# === view derivada (joinada) ===
MEM_TABELA: list[dict] = []

# === índices ===
IDX_AGRO: dict[tuple[int, str, str], dict] = {}
IDX_RACAO: dict[int, dict] = {}
IDX_PRODUTOR: dict[int, dict] = {}

# === IO helpers ===
def salvar_txt(caminho: Path, linhas: list[str]) -> None:
    caminho.write_text("\n".join(linhas), encoding="utf-8")

def salvar_json(caminho: Path, obj: dict | list) -> None:
    caminho.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

def br_int(v: int) -> str:
    """Inteiro com separador de milhar no padrão BR."""
    return f"{int(v):,}".replace(",", ".")  # 123456 -> 123.456

def br_ton(v: float) -> str:
    """Toneladas com 2 casas e separador BR + sufixo ' t'."""
    return f"{float(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " t"

def br_moeda(v: float) -> str:
    """Moeda BR com 2 casas."""
    return "R$ " + f"{float(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

def render_kv_box(
    title: str | None,
    rows: list[tuple[str, str]],
    left_pad: int = 1,
    right_pad: int = 1,
    hchar: str = "-",
    vchar: str = "|",
    corner: str = "+",
) -> str:
    """
    Renderiza um 'cartão' com borda, alinhando rótulos à esquerda e valores à direita.
    A largura é calculada pelo maior conteúdo (título ou linhas).
    """
    # larguras de rótulo e valor
    lbl_w = max((len(k) for k, _ in rows), default=0)
    val_w = max((len(v) for _, v in rows), default=0)

    # espaço interno mínimo com linhas (pads + " : " = 3)
    inner_needed = left_pad + lbl_w + 3 + val_w + right_pad
    title_len = len(title) if title else 0
    inner_w = max(inner_needed, title_len)

    # helpers
    top = f"{corner}{hchar * (inner_w + 2)}{corner}"
    sep = f"{corner}{hchar * (inner_w + 2)}{corner}"

    out = []

    # quebra de linha antes do box
    out.append("")

    # título
    if title:
        out.append(top)
        out.append(f"{vchar} {title.ljust(inner_w)} {vchar}")
        out.append(sep)
    else:
        out.append(top)

    # linhas k:v
    for k, v in rows:
        fixed = left_pad + lbl_w + 3 + val_w + right_pad
        extra = inner_w - fixed  # resíduo para fechar a borda
        out.append(
            f"{vchar} "
            f"{' ' * left_pad}{k.ljust(lbl_w)} : {v.rjust(val_w)}{' ' * right_pad}"
            f"{' ' * extra} {vchar}"
        )

    out.append(top)
    return "\n".join(out)


def render_table(headers: list[str], rows: list[list[str]], aligns: list[str] | None = None) -> str:
    """
    Renderiza uma tabela única com cabeçalhos e linhas.

    headers -> lista com nomes das colunas
    rows    -> lista de listas (cada linha)
    aligns  -> lista com 'left' ou 'right' por coluna (opcional)
    """
    n = len(headers)
    if aligns is None or len(aligns) != n:
        aligns = ["left"] * n

    # largura máxima por coluna
    col_widths: list[int] = []
    for i in range(n):
        col_items = [str(r[i]) for r in rows] if rows else []
        col_widths.append(max(len(str(headers[i])), *(len(x) for x in col_items)) if col_items else len(str(headers[i])))

    def fmt_cell(text: str, i: int) -> str:
        w = col_widths[i]
        t = str(text)
        return f" {t.rjust(w)} " if aligns[i] == "right" else f" {t.ljust(w)} "

    sep = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"
    header_line = "|" + "|".join(fmt_cell(headers[i], i) for i in range(n)) + "|"
    row_lines = ["|" + "|".join(fmt_cell(rows[r][c], c) for c in range(n)) + "|" for r in range(len(rows))]

    return "\n".join([sep, header_line, sep] + row_lines + [sep])

def br_kg(v: float) -> str:
    """Quilos com 2 casas no padrão BR + sufixo ' kg'."""
    return f"{float(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " kg"
