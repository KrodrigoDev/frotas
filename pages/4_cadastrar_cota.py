import streamlit as st
import pandas as pd
from datetime import date

from src.utils import sidebar
from src.utils.dashboard_components import inject_global_css
from src.utils.streamlit_utils import refresh_app
from src.model.database import read_table, insert_row
from src.model.motorista import read_table_motorista
from src.model.calendario import read_table_calendario, semana_ano_domingo, semana_do_mes

st.set_page_config(page_title="Cotas de Combustível", layout="wide")
inject_global_css()
sidebar.padrao_importacao_pagina()

st.subheader("Cadastro de Cotas de Combustível")

col = st.columns(1, border=True)[0]

with col:
    valor_medio_gasolina = st.number_input("Valor Médio da Gasolina Comum", min_value=5.72, max_value=7.0, step=0.5)

    col_solicitado, col_liberado = st.columns(2)

    with col_solicitado:
        litros_solicitados = st.number_input(
            label="Quantidade Solicitada (Litros)",
            min_value=0.0,
            max_value=200.0,
            step=1.0
        )

        valor_solicitado = litros_solicitados * valor_medio_gasolina
        st.markdown(f"**Valor estimado da solicitação:** R$ {valor_solicitado:,.2f}")

    with col_liberado:
        litros_liberados = st.number_input(
            label="Quantidade Liberada (Litros)",
            min_value=0.0,
            max_value=200.0,
            step=1.0
        )

        valor_liberado = litros_liberados * valor_medio_gasolina
        st.markdown(f"**Valor autorizado para liberação:** R$ {valor_liberado:,.2f}")

with st.form(key="form_cota", clear_on_submit=True):
    data_liberacao = st.date_input("Data de Liberação", value=date.today())

    col_carro, col_motorista = st.columns(2)

    with col_carro:
        df_carro = read_table("veiculos")
        df_carro["selecao_carro"] = df_carro["placa"] + " - " + df_carro["modelo"]
        carro = st.selectbox(
            label="Veículo (Placa e Modelo)",
            options=["Selecione..."] + df_carro["selecao_carro"].tolist(),
        )

    with col_motorista:
        df_motorista = read_table_motorista()
        motorista = st.selectbox(
            label="Motorista",
            options=["Selecione..."] + df_motorista["nome"].tolist(),
        )

    extra = st.checkbox("Marcar como cota extra (fora da cota semanal)")
    submit_viagem = st.form_submit_button("Confirmar Liberação")

    # === Validação e resultado ===
    if submit_viagem:

        if carro == "Selecione..." or motorista == "Selecione...":
            st.error("Preencha todos os campos antes de cadastrar uma cota.")

        else:
            df_cota = read_table("cotas")
            df_calendario = read_table_calendario()

            data_liberacao_dt = pd.to_datetime(data_liberacao)
            data_minima = df_calendario['Data'].min()

            if data_liberacao_dt < data_minima:
                st.error(f"Escolha uma data superior a {data_minima.strftime('%d/%m/%Y')}.")
                st.stop()

            semana_ref = df_calendario.loc[
                df_calendario["Data"] == data_liberacao_dt, "Semana Ano"
            ].values[0]

            ano_ref = df_calendario.loc[
                df_calendario["Data"] == data_liberacao_dt, "Ano"
            ].values[0]

            # === Calcula semana e ano das cotas existentes ===
            df_cota["data_liberacao"] = pd.to_datetime(df_cota["data_liberacao"])
            df_cota["ano"] = df_cota["data_liberacao"].dt.year

            df_cota["semana_ano"] = df_cota["data_liberacao"].apply(semana_ano_domingo)
            df_cota["semana_mes"] = df_cota["data_liberacao"].apply(semana_do_mes)

            id_motorista = df_motorista.loc[df_motorista['nome'] == motorista, 'id'].iloc[0]

            id_carro = df_carro.loc[df_carro['selecao_carro'] == carro, 'id'].iloc[0]

            # === Filtra cotas do motorista naquela semana ===
            cotas_semana = df_cota[
                (df_cota["motorista_id"] == id_motorista)
                & (df_cota["ano"] == ano_ref)
                & (df_cota["semana_ano"] == semana_ref)
                & (df_cota["extra"] == False)
                ]

            intervalo_semana = df_calendario[df_calendario["Data"] == data_liberacao_dt]['Intervalo Semana'].iloc[0]

            if not cotas_semana.empty and not extra:
                st.error(
                    f"O motorista *{motorista}* já possui uma **cota inicial** registrada "
                    f"no período **{intervalo_semana}**. "
                    f"Caso seja necessário novo lançamento nesta semana, "
                    f"marque a opção **Cota Extra**."
                )
            else:
                nova_cota = {
                    "motorista_id": int(id_motorista),
                    "veiculo_id": int(id_carro),
                    "valor": round(float(valor_liberado), 2),
                    "extra": bool(extra),
                    "data_liberacao": data_liberacao,
                    "litros_liberados": litros_liberados,
                    "litros_solicitados": litros_solicitados
                }

                id_cota = insert_row('cotas', nova_cota)

                st.success(f"Cota cadastrada com sucesso para o motorista {motorista}!")
                refresh_app(delay=1.6)