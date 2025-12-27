from datetime import datetime
import os

from sqlalchemy import create_engine, text
import pandas as pd
from dotenv import load_dotenv
import streamlit as st

load_dotenv()


def get_engine():
    user = os.getenv("USER")
    password = os.getenv("PASSWORD")
    host = os.getenv("HOST")
    port = os.getenv("PORT")
    dbname = os.getenv("DBNAME")
    conn_str = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{dbname}"
    return create_engine(conn_str)


@st.cache_data
def read_table(table_name: str):
    engine = get_engine()
    return pd.read_sql(f"SELECT * FROM {table_name}", engine)


def insert_row(table_name: str, data: dict):
    """
    Insere uma linha em qualquer tabela.
    Exemplo de uso:
      insert_row('motorista', {'nome': 'João', 'cnh': '12345'})
    """

    data_common = {
        'created_at': datetime.now(),
        'updated_at': datetime.now()
    }

    data.update(data_common)

    engine = get_engine()
    columns = ', '.join(data.keys())
    values = ', '.join([f":{key}" for key in data.keys()])
    query = text(f"INSERT INTO {table_name} ({columns}) VALUES ({values}) RETURNING id;")

    with engine.begin() as conn:
        result = conn.execute(query, data)
        inserted_id = result.scalar()  # retorna o id (se existir RETURNING)
        return inserted_id


def update_rows(table_name, original_df, edited_df, colunas_editaveis):
    engine = get_engine()

    diffs = edited_df.compare(original_df)

    cols_edit = colunas_editaveis.get(table_name, [])

    if diffs.empty:
        return {"status": "ok", "rows": 0}

    erros = []

    for row_id in diffs.index.get_level_values(0).unique():
        original_row = original_df.loc[row_id]
        edited_row = edited_df.loc[row_id]

        for col in cols_edit:
            before = original_row[col]
            after = edited_row[col]

            if before not in [None, "", " "] and after in [None, "", " "]:
                erros.append(f"Linha ID {row_id}: o campo '{col}' não pode ser alterado para vazio ou None.")

    if erros:
        return {
            "status": "erro",
            "mensagens": erros
        }

    with engine.begin() as conn:
        for row_id in diffs.index.get_level_values(0).unique():
            atual = edited_df.loc[row_id]
            dados = atual.to_dict()

            set_clause = ", ".join([f"{col} = :{col}" for col in cols_edit])

            query = text(f"""
                UPDATE {table_name}
                SET {set_clause}
                WHERE id = :id
            """)

            conn.execute(query, dados)

    return {"status": "ok", "rows": len(diffs)}


def delete_row(table_name, row_id):
    engine = get_engine()
    with engine.begin() as conn:
        query = text(f"DELETE FROM {table_name} WHERE id = :id")
        conn.execute(query, {"id": row_id})
