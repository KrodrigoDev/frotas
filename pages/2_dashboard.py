import streamlit as st

from src.service.data_service import load_and_prepare_data, filtrar_dados
from src.view import mapa
from src.service.metrics_service import calcular_metrics, texto_prev_combustivel
from src.utils import sidebar
from src.utils.dashboard_components import inject_global_css, mostrar_tabela

st.set_page_config(page_title="Dashboard", layout="wide")
inject_global_css()
sidebar.padrao_importacao_pagina()

# --- Carregar dados ---
df, df_motorista, df_calendario, df_ponto, df_carro, df_cota = load_and_prepare_data()

# --- Filtros ---
col_filtros = st.columns(1, border=True)[0]

with col_filtros:
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        motorista = st.selectbox("Motorista", df_motorista["nome"].tolist())
    with col2:
        ano = st.selectbox("Ano de Referência", sorted(df_calendario["Ano"].unique().tolist()))
    with col3:
        df_calendario = df_calendario[df_calendario["Ano"] == ano]
        meses_ordenados = (
            df_calendario[["Nome Mês", "Mês"]]
            .drop_duplicates()
            .sort_values("Mês")["Nome Mês"]
            .tolist()
        )
        mes = st.selectbox("Mês de Referência", meses_ordenados)

    with col4:
        df_calendario = df_calendario[df_calendario['Nome Mês'] == mes]

        semana = st.selectbox("Semana de Referência", sorted(df_calendario["Intervalo Semana"].unique().tolist()))

# --- Aplicar tratamento e filtros ---
df, df_calendario, df_ponto, df_cota, df_carro = filtrar_dados(
    df, df_motorista, df_calendario, df_ponto, df_cota, df_carro, motorista, ano, mes, semana
)

if df.empty:
    st.warning("Nenhuma viagem foi registrada no período selecionado.")
    st.stop()
elif df_cota.empty:
    st.warning("Não há cota cadastrada para o período selecionado. Cadastre a cota inicial da semana.")
    st.stop()
else:
    df_soma_km, tot_km_previsto, l_gastos, l_abastecido, tot_cota_liberada, valor_gasto_km_rodado = calcular_metrics(
        df, df_carro, df_cota
    )

    # --- Mapa e calendário ---
    col_mapa, col_calendario = st.columns([6, 4], border=True)

    with col_mapa:

        mapa.exibir_mapa_rotas(df_ponto)

    with col_calendario:
        mostrar_tabela(df_calendario, 'Calendário Semanal')

        st.markdown("<div class='block-space'></div>", unsafe_allow_html=True)
        st.markdown("<hr>", unsafe_allow_html=True)

        st.markdown("<h4>Alerta de Reabastecimento</h4>", unsafe_allow_html=True)

        texto_alerta = texto_prev_combustivel(df_soma_km, df_cota)
        st.markdown(texto_alerta, unsafe_allow_html=True)

    st.markdown("<div class='block-space'></div>", unsafe_allow_html=True)

    # --- Tabela e cards ---
    col_tabela, col_cards = st.columns([7, 3], border=True)

    with col_tabela:
        df_soma_km['Distância Prevista'] = df_soma_km['Distância Prevista'].apply(lambda x: f'{x:>6.1f} KM')

        for coluna in ['Combustivel Inicial', 'Consumo Estimado', 'Combustivel Final']:
            df_soma_km[coluna] = df_soma_km[coluna].apply(lambda x: f'{x:>6.1f} L')

        mostrar_tabela(df_soma_km, 'Planejamento de Combustível por Viagem')

    with col_cards:
        st.markdown("<h4>Resumo de Consumo</h4>", unsafe_allow_html=True)

        # --- BLOCO: COTA LIBERADA ---
        st.markdown("<h6>Liberado</h6>", unsafe_allow_html=True)

        col_valor, col_litros = st.columns(2)
        with col_valor:
            st.metric(
                label="__",
                value=f"R$ {tot_cota_liberada}",
                label_visibility="hidden"
            )
        with col_litros:
            st.metric(
                label="__",
                value=f"{l_abastecido} L",
                label_visibility="hidden"
            )

        st.markdown("<hr>", unsafe_allow_html=True)

        # --- BLOCO: CONSUMO PREVISTO ---
        st.markdown("<h6>Estimado</h6>", unsafe_allow_html=True)
        col_valor2, col_litros2 = st.columns(2)

        with col_valor2:
            st.metric(
                label="__",
                value=f"R$ {valor_gasto_km_rodado}",
                label_visibility="hidden"
            )

        with col_litros2:
            st.metric(
                label="__",
                value=f"{l_gastos} L",
                label_visibility="hidden"
            )
