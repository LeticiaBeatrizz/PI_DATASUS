import os
import re
import sqlite3

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
SQL_PATH = os.path.join(DATA_DIR, "vacinacao_resumo_vacinacao_agregada.sql")
DB_PATH = os.path.join(DATA_DIR, "vacinacao.db")

TABELA = "vacinacao_agregada"

SCHEMA = f"""
CREATE TABLE {TABELA} (
    id INTEGER PRIMARY KEY,
    tp_sexo_paciente TEXT,
    sg_uf_estabelecimento TEXT,
    co_vacina_grupo_atendimento INTEGER,
    co_estrategia_vacinacao INTEGER,
    dt_vacina TEXT,              -- ISO "AAAA-MM-DD" (ordena e compara como texto)
    qtd_doses INTEGER NOT NULL
)
"""
INDICES = ["dt_vacina", "sg_uf_estabelecimento"]

PREFIXO = f"INSERT INTO `{TABELA}` VALUES ("

LINHA = re.compile(
    r"^(\d+),(NULL|'[A-Za-z]'),(NULL|'[A-Za-z]{2}'),(NULL|\d+),(NULL|\d+),"
    r"(NULL|'\d{4}-\d{2}-\d{2}'),(\d+)$"
)


def _texto(valor):
    return None if valor == "NULL" else valor.strip("'")


def _inteiro(valor):
    return None if valor == "NULL" else int(valor)


def _converter(linha_sql, numero_linha_arquivo):
    corpo = linha_sql[len(PREFIXO):].rstrip()
    if not corpo.endswith(");"):
        raise ValueError(f"linha {numero_linha_arquivo}: INSERT não termina em ');'")
    registros = []
    for bruto in corpo[:-2].split("),("):
        m = LINHA.match(bruto)
        if not m:
            raise ValueError(
                f"linha {numero_linha_arquivo}: registro fora do formato esperado: {bruto[:80]!r}"
            )
        id_, sexo, uf, grupo, estrategia, data, doses = m.groups()
        registros.append((
            int(id_), _texto(sexo), _texto(uf), _inteiro(grupo),
            _inteiro(estrategia), _texto(data), int(doses),
        ))
    return registros


def importar(sql_path=SQL_PATH, db_path=DB_PATH):
    if not os.path.exists(sql_path):
        raise FileNotFoundError(f"Dump de vacinação não encontrado: {sql_path}")

    temporario = db_path + ".tmp"
    if os.path.exists(temporario):
        os.remove(temporario)

    print(f"Importando dump -> {db_path}")
    conexao = sqlite3.connect(temporario)
    try:
        with conexao:
            conexao.execute(SCHEMA)
            total = 0
            with open(sql_path, "r", encoding="utf-8") as arquivo:
                for numero, linha in enumerate(arquivo, start=1):
                    if not linha.startswith(PREFIXO):
                        continue
                    registros = _converter(linha, numero)
                    conexao.executemany(
                        f"INSERT INTO {TABELA} VALUES (?, ?, ?, ?, ?, ?, ?)", registros
                    )
                    total += len(registros)
            if total == 0:
                raise ValueError("Nenhum INSERT encontrado no dump.")
            for coluna in INDICES:
                conexao.execute(f"CREATE INDEX idx_{TABELA}_{coluna} ON {TABELA} ({coluna})")
        soma = conexao.execute(f"SELECT SUM(qtd_doses) FROM {TABELA}").fetchone()[0]
    except Exception:
        conexao.close()
        os.remove(temporario)
        raise
    conexao.close()

    os.replace(temporario, db_path)
    print(f"  {TABELA}: {total} registros, {soma} doses no total")
    print("Concluído.")


def banco_desatualizado(sql_path=SQL_PATH, db_path=DB_PATH):
    if not os.path.exists(db_path):
        return True
    if not os.path.exists(sql_path):
        return False
    return os.path.getmtime(sql_path) > os.path.getmtime(db_path)


def garantir_banco(sql_path=SQL_PATH, db_path=DB_PATH):
    if banco_desatualizado(sql_path, db_path):
        importar(sql_path, db_path)
        return True
    return False


if __name__ == "__main__":
    importar()
