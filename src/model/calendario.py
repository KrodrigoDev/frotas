import pandas as pd
from datetime import datetime, timedelta


def semana_ano_domingo(data):
    primeiro_dia_ano = datetime(data.year, 1, 1)
    domingo_inicio_ano = primeiro_dia_ano - timedelta(days=((primeiro_dia_ano.weekday() + 1) % 7))
    return ((data - domingo_inicio_ano).days // 7) + 1


def semana_do_mes(data):
    primeiro_dia_mes = datetime(data.year, data.month, 1)
    domingo_inicio = primeiro_dia_mes - timedelta(days=((primeiro_dia_mes.weekday() + 1) % 7))
    return ((data - domingo_inicio).days // 7) + 1


def read_table_calendario() -> pd.DataFrame:
    datas = pd.date_range(start="2025-09-01", end="2026-12-31", freq="D")

    df = pd.DataFrame({"Data": datas})

    # Colunas básicas
    df["Ano"] = df["Data"].dt.year
    df["Nome Mês"] = df["Data"].dt.month_name(locale="pt_BR")
    df["Mês Abreviado"] = df["Data"].dt.strftime("%b")
    df["Dia"] = df["Data"].dt.day
    df["Mês"] = df["Data"].dt.month
    df["Trimestre"] = "T" + ((df["Data"].dt.month - 1) // 3 + 1).astype(str)
    df["Semestre"] = "S" + ((df["Data"].dt.month - 1) // 6 + 1).astype(str)
    df["Mês-Ano"] = df["Data"].dt.strftime("%b-%Y")
    df["Data por Extenso"] = df["Data"].dt.strftime("%d de %B de %Y")

    # Nome do dia
    df["Semana Dia Nome"] = df["Data"].dt.day_name(locale="pt_BR")

    # Dia da semana (1 = domingo, 7 = sábado)
    df["Semana Dia"] = ((df["Data"].dt.weekday + 1) % 7) + 1

    df["Semana do Mês"] = df["Data"].apply(semana_do_mes)

    # Semana do ano (com domingo como início)
    df["Semana Ano"] = df["Data"].apply(semana_ano_domingo)

    df["chave"] = df["Mês-Ano"] + "-" + df["Semana do Mês"].astype(str)

    df_semana = (
        df.groupby("chave")
        .agg(
            inicio_semana=("Data", "min"),
            fim_semana=("Data", "max"),
            qtd_dias=("Data", "count")
        )
        .reset_index()
    )
    df_semana = df_semana.astype({"qtd_dias": int})
    df_semana = df_semana[df_semana["qtd_dias"] > 1]

    df_semana["Intervalo Semana"] = (
            df_semana["inicio_semana"].dt.strftime("%d/%m/%Y")
            + " - "
            + df_semana["fim_semana"].dt.strftime("%d/%m/%Y")
    )

    df = df.merge(
        df_semana[["chave", "inicio_semana", "fim_semana", "Intervalo Semana"]],
        on="chave",
        how="left"
    )

    df = df[df["Intervalo Semana"].notna()]

    return df