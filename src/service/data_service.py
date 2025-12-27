import streamlit as st
import pandas as pd

from src.model.database import read_table
from src.model.calendario import read_table_calendario
from src.model.motorista import read_table_motorista


def load_and_prepare_data():
    """Carrega e retorna todos os datasets com tipos e merges padronizados"""

    # --- Leitura dos dados ---
    df_trecho = read_table('trechos')

    if df_trecho.empty:
        st.warning(
            "Nenhum dado disponível para exibição. "
            "Acesse o menu de **Viagens e Trechos**, cadastre uma viagem "
            "e inclua pelo menos um trecho para habilitar esta página."
        )
        st.stop()

    df_viagem = read_table('viagens')
    df_carro = read_table('veiculos')
    df_cota = read_table('cotas')
    df_motorista = read_table_motorista()
    df_calendario = read_table_calendario()


    df_ponto = df_trecho.copy()

    df_ponto = df_ponto.explode("rotas", ignore_index=True)
    df_ponto = pd.concat(
    [df_ponto.drop(columns=["rotas"]),
     df_ponto["rotas"].apply(pd.Series)],
    axis=1
    )

    df_ponto.columns = ['id', 'ordem_trecho', 'descricao', 'km_previstos', 'viagem_id', 'created_at',
      'updated_at', 'tipo', 'ordem_ponto', 'latitude', 'longitude']

    # --- Merge principal viagens com trechos ---
    df = pd.merge(
        df_viagem,
        df_trecho,
        how="left",
        left_on="id",
        right_on="viagem_id",
        suffixes=("_df_viagem", "_df_trecho")
    )

    # --- Conversão de datas ---
    df['data_partida'] = pd.to_datetime(df['data_partida'], errors='coerce')
    df['data_relacionamento'] = df['data_partida'].dt.normalize()

    df_calendario['Data'] = pd.to_datetime(df_calendario['Data'], errors='coerce').dt.normalize()
    df_cota['data_liberacao'] = pd.to_datetime(df_cota['data_liberacao'], errors='coerce').dt.normalize()

    # --- Trazendo mais informações sobre cada ponto ---
    df_ponto = df_ponto.merge(df[['id_df_trecho', 'itinerario', 'descricao', 'data_partida']],
                              left_on='id', right_on='id_df_trecho', how='left'
                              )

    return df, df_motorista, df_calendario, df_ponto, df_carro, df_cota


def modificar_calendario(df, df_cota, df_calendario):
    # --- Contar viagens por dia ---
    viagens_por_dia = (
        df.groupby(["data_relacionamento", "itinerario"])
        .size()
        .reset_index(name="qtd_trechos")
    )

    viagens_por_dia_total = (
        viagens_por_dia.groupby("data_relacionamento")["itinerario"]
        .nunique()
        .to_dict()
    )

    # --- Agrupar cotas por data ---
    cotas_por_dia = (
        df_cota.groupby("data_liberacao")
        .agg(qtd_cotas=("id", "count"), valor_total=("valor", "sum"))
        .reset_index()
    )

    cotas_por_dia_dict = cotas_por_dia.set_index("data_liberacao").to_dict(orient="index")

    # --- Funções de extração de dados ---
    def qtd_viagens_dia(data):
        return viagens_por_dia_total.get(data, 0)

    def qtd_cotas_dia(data):
        info = cotas_por_dia_dict.get(data, None)
        if info:
            return info["qtd_cotas"]
        return 0

    def valor_cotas_dia(data):
        info = cotas_por_dia_dict.get(data, None)
        if info:
            return info["valor_total"]
        return 0.0

    # --- Aplicar sobre o calendário ---
    df_calendario["Viagens"] = df_calendario["Data"].apply(qtd_viagens_dia)
    df_calendario["Cotas Liberadas"] = df_calendario["Data"].apply(qtd_cotas_dia)
    df_calendario["Valor das Cotas (R$)"] = df_calendario["Data"].apply(valor_cotas_dia)

    # --- Substituir zeros por '-' apenas para visualização ---
    df_calendario["Viagens"] = df_calendario["Viagens"].replace(0, "-")
    df_calendario["Cotas Liberadas"] = df_calendario["Cotas Liberadas"].replace(0, "-")
    df_calendario["Valor das Cotas (R$)"] = df_calendario["Valor das Cotas (R$)"].apply(
        lambda v: f"R$ {v:,.2f}" if v > 0 else "-"
    )

    df_calendario["Viagens"] = df_calendario["Viagens"].astype(str)
    df_calendario["Cotas Liberadas"] = df_calendario["Cotas Liberadas"].astype(str)
    df_calendario["Valor das Cotas (R$)"] = df_calendario["Valor das Cotas (R$)"].astype(str)

    df_calendario = df_calendario[['Semana Dia Nome', 'Dia', 'Viagens', 'Cotas Liberadas', 'Valor das Cotas (R$)']]
    df_calendario = df_calendario.rename(columns={"Semana Dia Nome": "Dia da Semana"})

    return df_calendario


def filtrar_dados(df, df_motorista, df_calendario, df_ponto, df_cota, df_carro,
                  motorista_nome, ano, mes, semana):
    """
    Aplica filtros de motorista e período (ano, mês, semana),
    garantindo que dados inexistentes não causem erros e exibindo avisos no Streamlit.
    """

    # --- Valida parâmetros obrigatórios ---
    if df.empty or df_motorista.empty or df_calendario.empty:
        return df, df_calendario, df_ponto, df_cota, df_carro

    # --- Filtra calendário ---
    df_cal = df_calendario[
        (df_calendario["Ano"] == ano) &
        (df_calendario["Nome Mês"] == mes) &
        (df_calendario["Intervalo Semana"] == semana)
        ].copy()

    if df_cal.empty:
        return df.head(0), df_cal, df_ponto.head(0), df_cota.head(0), df_carro.head(0)

    # --- Filtra motorista ---
    motorista_selecionado = df_motorista[df_motorista["nome"] == motorista_nome]

    if motorista_selecionado.empty:
        return df.head(0), df_cal, df_ponto.head(0), df_cota.head(0), df_carro.head(0)

    id_motorista = motorista_selecionado["id"].iloc[0]

    # --- Filtra dados do motorista ---
    df = df[df["motorista_id"] == id_motorista].copy()
    df_cota = df_cota[df_cota["motorista_id"] == id_motorista].copy()

    if df.empty:
        return df, df_cal, df_ponto.head(0), df_cota, df_carro.head(0)

    # --- Filtra intervalo de datas ---
    data_inicial = df_cal["Data"].min()
    data_final = df_cal["Data"].max()

    df = df[
        (df["data_relacionamento"] >= data_inicial) &
        (df["data_relacionamento"] <= data_final)
        ].copy()

    df_cota = df_cota[
        (df_cota["data_liberacao"] >= data_inicial) &
        (df_cota["data_liberacao"] <= data_final)
        ].copy()

    # --- Filtra pontos relacionados aos trechos das viagens ---
    if "id_df_trecho" in df.columns and not df["id_df_trecho"].isna().all():
        trechos = df["id_df_trecho"].dropna().unique().tolist()
        df_ponto = df_ponto[df_ponto["id"].isin(trechos)].copy()
    else:
        df_ponto = df_ponto.head(0)

    # --- Modifica calendário (se aplicável) ---
    df_cal = modificar_calendario(df, df_cota, df_cal)

    # --- Filtra carro utilizado ---
    if "veiculo_id" in df.columns and not df["veiculo_id"].isna().all():
        id_carro_utilizado = df["veiculo_id"].iloc[0]
        df_carro = df_carro[df_carro["id"] == id_carro_utilizado].copy()
    else:
        df_carro = df_carro.head(0)

    return df, df_cal, df_ponto, df_cota, df_carro
