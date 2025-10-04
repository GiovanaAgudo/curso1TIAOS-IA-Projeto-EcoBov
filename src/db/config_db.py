import oracledb
import crayons as cr

def get_connection():
    try:
        conn = oracledb.connect(
            user="RM566773",
            password="110700",
            dsn="oracle.fiap.com.br:1521/ORCL",
        )
        print(cr.green("\n✔ Conexão com banco de dados Oracle estabelecida com sucesso"))
        print("➤  Sugestão: iniciar com menu 1)\n")
        return conn
    except Exception as e:
        print(f"[ERRO BD] Falha ao conectar: {e}")
        raise
