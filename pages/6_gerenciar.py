import streamlit as st

from src.model.database import read_table
from src.model.database import update_rows
from src.utils import sidebar
from src.utils.dashboard_components import inject_global_css

st.set_page_config(page_title="Gerenciar", layout="wide")
inject_global_css()
sidebar.padrao_importacao_pagina()

st.subheader("Gerenciar Dados")

# Tabs
tabs = st.tabs(["Viagens", "Cotas", "Motoristas", "Veículos"])

# Mapeamento das tabelas no banco
tabelas = {
    "Viagens": "viagens",
    "Cotas": "cotas",
    "Motoristas": "motoristas",
    "Veículos": "veiculos"
}

# Colunas editáveis por tabela
EDITAVEIS = {
    "viagens": ["itinerario", "quilometragem_prevista", "quilometragem_ida", "quilometragem_volta", "concluida", "data_conclusao"],
    "cotas": ["data_liberacao"],
    "motoristas": ["cnh_tipo"],
    "veiculos": ["placa", "modelo", "ano", "quilometragem", "consumo_medio"],
}

for tab, nome_tabela in zip(tabs, tabelas.values()):

    with tab:

        df = read_table(nome_tabela)

        if f"{nome_tabela}_original" not in st.session_state:
            st.session_state[f"{nome_tabela}_original"] = df.copy()

        df_original = st.session_state[f"{nome_tabela}_original"]

        column_config = {}
        for col in df.columns:
            column_config[col] = st.column_config.Column(
                disabled=(col not in EDITAVEIS[nome_tabela])
            )

        df_editado = st.data_editor(
            df,
            hide_index=True,
            num_rows="fixed",
            column_config=column_config
        )

        if st.button(f"Salvar alterações {nome_tabela}", key=f"save_{nome_tabela}"):

            resultado = update_rows(
                nome_tabela,
                df_original.copy(),
                df_editado.copy(),
                EDITAVEIS
            )

            if resultado["status"] == "erro":
                for msg in resultado["mensagens"]:
                    st.warning(msg)

            if resultado["rows"] > 0:
                st.success(f"{resultado['rows']} registro(s) atualizado(s)!")
                st.session_state[f"{nome_tabela}_original"] = df_editado.copy()
            else:
                st.info("Nenhuma alteração identificada.")


        # st.divider()
        # st.subheader("Excluir registro")
        #
        # id_para_excluir = st.selectbox(
        #     f"Selecione o ID para excluir da tabela {nome_tabela}",
        #     df["id"].tolist(),
        #     key=f"delete_select_{nome_tabela}"
        # )
        #
        # if st.button(f"Excluir ID {id_para_excluir}", key=f"delete_btn_{nome_tabela}"):
        #     delete_row(nome_tabela, id_para_excluir)
        #     st.success(f"Registro {id_para_excluir} excluído com sucesso!")
        #
        #     df_atualizado = read_table(nome_tabela)
        #     st.session_state[f"{nome_tabela}_original"] = df_atualizado.copy()
        #     st.rerun()