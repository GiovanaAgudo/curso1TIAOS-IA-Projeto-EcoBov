from __future__ import annotations

import json
import src.db.config_db as dbOracle
import src.db.queries as queries
import src.services.shared as shared
import src.services.produtores as produtores
import src.services.emissoes as emissoes
import src.services.racao as racao
import src.services.comparativos as comparativos
import crayons as cr

#Helpers de CLI
def input_int(msg: str) -> int:
    while True:
        s = input(msg).strip()
        if s.isdigit():
            return int(s)
        print(cr.red("✘   Entrada inválida, digite um número inteiro.\n"))

def input_str(msg: str) -> str:
    while True:
        s = input(msg).strip()
        if s.isalpha():
            return str(s)
        print(cr.red("✘   Entrada inválida, digite um texto.\n"))

def menu():
    print(cr.cyan("\n𒐰         Ração ꧖EcoBov 𓄃  Menu principal       𒐰"))
    print("\n1 - Consultar ID Produtor por nome Fantasia")
    print("2 - Consultar dados de Produtores")
    print("3 - Consultar emissão de metano (CH4) por Produtor")
    print("4 - Consultar tabela nutricional EcoBov")
    print("5 - Comparativos e vantagens EcoBov")
    print("6 - Sair")


#Loader (Oracle -> memória)
def _rows(cur) -> list[dict]:
    cols = [c[0].lower() for c in cur.description]
    return [{cols[i]: r[i] for i in range(len(cols))} for r in cur]

def carregar_memoria_do_bd() -> tuple[int, int, int]:
    shared.AGRO.clear(); shared.RACAO.clear(); shared.PROD_GADO.clear()
    shared.IDX_AGRO.clear(); shared.IDX_RACAO.clear(); shared.IDX_PRODUTOR.clear()
    shared.MEM_TABELA.clear()

    conn = None
    cur = None
    try:
        conn = dbOracle.get_connection()
        cur = conn.cursor()

        # 1) AGRO
        cur.execute(queries.SQL_AGRO)
        shared.AGRO.extend(_rows(cur))
        for a in shared.AGRO:
            chave = (int(a["id_produtor"]), a["regiao"], a["porte_produtor"])
            shared.IDX_AGRO[chave] = a

        # 2) RACAO
        cur.execute(queries.SQL_RACAO)
        shared.RACAO.extend(_rows(cur))
        for r in shared.RACAO:
            shared.IDX_RACAO[int(r["racao_gado_id"])] = r

        # 3) PROD_GADO
        cur.execute(queries.SQL_PROD_GADO)
        shared.PROD_GADO.extend(_rows(cur))

        # 4) View + índices
        for p in shared.PROD_GADO:
            pid   = int(p["id_produtor"])
            rid   = int(p["racao_gado_id"])
            reg   = p["regiao"]
            porte = p["porte_produtor"]

            a = shared.IDX_AGRO.get((pid, reg, porte), {})
            r = shared.IDX_RACAO.get(rid, {})

            item = {
                "id_produtor": pid,
                "nome_fantasia": p.get("nome_fantasia") or a.get("nome_fantasia"),
                "regiao": reg,
                "porte_produtor": porte,
                "racao_id": rid,
                "nome_racao": r.get("nome_racao"),
                "valor_kg_racao": float(p.get("valor_kg_racao") or r.get("valor_kg_racao") or 0),
                "cabecas": int(p.get("cabecas_gado") or 0),
                "t_racao_mensal": float(p.get("t_racao_mensal") or 0),
                "t_racao_anual": float(p.get("t_racao_anual") or 0),
                "gasto_mensal_racao": float(p.get("gasto_mensal_racao") or 0),
                "gasto_anual_racao": float(p.get("gasto_anual_racao") or 0),
            }

            shared.MEM_TABELA.append(item)
            shared.IDX_PRODUTOR[pid] = item

        return (len(shared.AGRO), len(shared.RACAO), len(shared.PROD_GADO))

    except Exception as e:
        print(f"[ERRO BD] Falha ao carregar dados: {e}")
        return (0, 0, 0)

    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


# ============= Programa principal =============
def main():
    carregar_memoria_do_bd()

    while True:
        menu()
        opcao = input_int(cr.cyan("\n✎   Escolha uma opção: "))

        if opcao == 1:
            termo = input_str(cr.cyan("\n✎   Digite parte do Nome Fantasia: "))
            resultados = produtores.consultar_id_por_nome_fantasia(termo)
            json_path = shared.DATA_DIR / "menu1_busca_por_nome.json"
            txt_path  = shared.DATA_DIR / "menu1_busca_por_nome.txt"

            if not resultados:
                print(cr.red(f"✘   Nome Fantasia'{termo}' não foi encontrado"))
                print(cr.yellow("\nLista completa de nomes fantasia e seus respectivos IDs:"))
                headers = ["NOME_FANTASIA", "ID_PRODUTOR"]
                rows = [[r["nome_fantasia"], r["id_produtor"]] for r in shared.PROD_GADO]
                print(cr.yellow(shared.render_table(headers, rows, aligns=["left", "right"])))
            else:
                headers = ["NOME_FANTASIA", "ID_PRODUTOR"]
                rows = [[r["NOME_FANTASIA"], r["ID_PRODUTOR"]] for r in resultados]
                table = (shared.render_table(headers, rows, aligns=["left", "right"]))
                print(cr.yellow(table))
                shared.salvar_json(json_path, {"termo": termo, "resultados": resultados})
                shared.salvar_txt(txt_path, [table])

        elif opcao == 2:
            pid = input_int(cr.cyan("\n✎   Informe o ID do produtor: "))
            res = produtores.consultar_dados_produtor(pid)
            json_path = shared.DATA_DIR / "menu2_dados_produtor.json"
            txt_path  = shared.DATA_DIR / "menu2_dados_produtor.txt"

            if not res:
                print(cr.red(f"✘   ID do produtor: '{pid}' não foi encontrado."))
                print(cr.yellow("\nLista completa de nomes fantasia e seus respectivos IDs:"))
                headers = ["NOME_FANTASIA", "ID_PRODUTOR"]
                rows = [[r["nome_fantasia"], r["id_produtor"]] for r in shared.PROD_GADO]
                print(cr.yellow(shared.render_table(headers, rows)))
            else:
                card = produtores.montar_cartao_dados_produtor(res)
                print(cr.yellow(card))
                shared.salvar_json(json_path, res)
                shared.salvar_txt(txt_path, [card])

        elif opcao == 3:
            pid = input_int(cr.cyan("\n✎   Informe o ID do produtor: "))
            res = emissoes.calcular_emissao_ch4_anual_detalhado(pid)
            json_path = shared.DATA_DIR / "menu3_emissao_ch4.json"
            txt_path  = shared.DATA_DIR / "menu3_emissao_ch4.txt"

            if not res:
                print(cr.red(f"✘   ID do produtor: '{pid}' não foi encontrado."))
                print(cr.yellow("\nLista completa de nomes fantasia e seus respectivos IDs:"))
                headers = ["NOME_FANTASIA", "ID_PRODUTOR"]
                rows = [[r["nome_fantasia"], r["id_produtor"]] for r in shared.PROD_GADO]
                print(cr.yellow(shared.render_table(headers, rows)))
            else:
                card = emissoes.montar_cartao_emissao_detalhado(res)
                print(cr.yellow(card))
                shared.salvar_json(json_path, res)
                shared.salvar_txt(txt_path, [card])

        elif opcao == 4:
            formula = racao.calcular_formula_ecobov()
            card    = racao.montar_tabela_formula(formula)    # sua função existente
            print(cr.yellow(card))
            shared.salvar_json(shared.DATA_DIR / "menu4_formula_ecobov.json", formula)
            shared.salvar_txt(shared.DATA_DIR / "menu4_formula_ecobov.txt", [card])

        elif opcao == 5:
            pid = input_int(cr.cyan("\n✎   Informe o ID do produtor: "))
            res = comparativos.calcular_comparativo_ecobov_media(pid)

            json_path = shared.DATA_DIR / "menu5_comparativo.json"
            txt_path  = shared.DATA_DIR / "menu5_comparativo.txt"

            if not res:
                print(cr.red(f"✘   ID do produtor: '{pid}' não foi encontrado."))
                print(cr.yellow("\nLista completa de nomes fantasia e seus respectivos IDs:"))
                headers = ["NOME_FANTASIA", "ID_PRODUTOR"]
                rows = [[r["nome_fantasia"], r["id_produtor"]] for r in shared.PROD_GADO]
                print(cr.yellow(shared.render_table(headers, rows)))
            else:
                card = comparativos.render_comparativo_media(res)
                print(cr.yellow(card))
                shared.salvar_json(json_path, res)
                shared.salvar_txt(txt_path, [card])


        elif opcao == 6:
            print(cr.green("\n𓄃   Obrigada por escolher Ração ꧖EcoBov   𓄃   "))

            break

        else:
            print("Opção inválida. Tente novamente.")


if __name__ == "__main__":
    main()