import pandas as pd
import numpy as np

VALOR_MEDIO_GASOLINA_COMUM = 5.72


def calcular_metrics(df, df_carro, df_cota):
    """
    Calcula métricas de combustível, incluindo Combustivel_Inicial, Combustivel_Final
    e Status_Cota_Previsto, mantendo valores negativos para indicar déficit.
    """

    # --- Litros abastecidos a partir do valor total liberado ---
    l_abastecido = round(df_cota["valor"].sum() / VALOR_MEDIO_GASOLINA_COMUM, 2)

    # --- Agrupa viagens ---
    df_soma_km = df.groupby(
        ['motorista_id', 'data_partida', 'itinerario'],
        as_index=False
    ).agg({'km_previstos': 'sum'})

    # --- Consumo médio global ---
    consumo_medio_global = df_carro['consumo_medio'].mean(skipna=True)
    if pd.isna(consumo_medio_global) or consumo_medio_global == 0:
        consumo_medio_global = np.nan

    # --- Calcula litros gastos por viagem ---
    def litros_para_km(km):
        if pd.isna(consumo_medio_global) or consumo_medio_global == 0:
            return 0.0
        return (km / consumo_medio_global) * 2

    df_soma_km['litros_gasto_viagem'] = df_soma_km['km_previstos'].apply(litros_para_km).round(2)

    # --- Ordena por motorista e data ---
    df_soma_km = df_soma_km.sort_values(
        by=['motorista_id', 'data_partida'],
        ascending=[True, True]
    ).reset_index(drop=True)

    # --- Consumo acumulado até a viagem atual ---
    df_soma_km['consumo_acumulado_incl_atual'] = df_soma_km.groupby('motorista_id')['litros_gasto_viagem'].cumsum()

    # --- Consumo anterior (sem incluir viagem atual) ---
    df_soma_km['consumo_anterior'] = (
        df_soma_km.groupby('motorista_id')['consumo_acumulado_incl_atual']
        .shift(1)
        .fillna(0.0)
    )

    # --- Combustível inicial ---
    df_soma_km['Combustivel_Inicial'] = (l_abastecido - df_soma_km['consumo_anterior']).round(2)

    # --- Combustível final (pode ser negativo) ---
    df_soma_km['Combustivel_Final'] = (df_soma_km['Combustivel_Inicial'] - df_soma_km['litros_gasto_viagem']).round(2)

    # --- Status da cota previsto ---
    limite_minimo = l_abastecido * 0.20

    def status_cota(saldo):
        if pd.isna(saldo):
            return None
        elif saldo <= 0:
            return "Insuficiente"
        elif saldo <= limite_minimo:
            return "Reduzido"
        else:
            return "Ok"

    df_soma_km['Status_Cota_Previsto'] = df_soma_km['Combustivel_Final'].apply(status_cota)

    # --- Métricas globais ---

    tot_km_previsto = df_soma_km['km_previstos'].sum()

    l_gastos = df_soma_km['litros_gasto_viagem'].sum()

    tot_cota_liberada = df_cota['valor'].sum()

    valor_gasto_por_km = l_gastos * VALOR_MEDIO_GASOLINA_COMUM

    # --- Colunas finais ---
    df_soma_km = df_soma_km[[
        'data_partida',
        'itinerario',
        'km_previstos',
        'Combustivel_Inicial',
        'litros_gasto_viagem',
        'Combustivel_Final',
        'Status_Cota_Previsto'
    ]]


    df_soma_km = df_soma_km.rename(columns={
        'data_partida':'Data',
        'km_previstos':'Distância Prevista',
        'itinerario':'Itinerário',
        'Combustivel_Inicial':'Combustivel Inicial',
        'litros_gasto_viagem':'Consumo Estimado',
        'Combustivel_Final':'Combustivel Final',
        'Status_Cota_Previsto':'Status',
    })

    df_soma_km["Data"] = df_soma_km["Data"].dt.strftime("%d/%m/%Y %H:%M:%S")

    return (
        df_soma_km,
        tot_km_previsto,
        round(l_gastos, 2),
        round(l_abastecido, 2),
        tot_cota_liberada,
        round(valor_gasto_por_km, 2)
    )


def texto_prev_combustivel(
    df_viagem: pd.DataFrame,
    df_cota: pd.DataFrame,
    modo: str = "deficit"  # "deficit" (padrão) ou "full_remaining"
) -> str:
    """
    Gera recomendação de reabastecimento.
    modo="deficit" -> recomenda apenas o complemento necessário (l_gastos - l_abastecido).
    modo="full_remaining" -> recomenda os litros das viagens restantes (a partir da viagem crítica),
                             sem subtrair o combustível que já existe.
    """

    # garante ordem cronológica
    df_viagem = df_viagem.sort_values("Data")

    # --- totais globais ---
    l_abastecido = round(df_cota["valor"].sum() / VALOR_MEDIO_GASOLINA_COMUM, 2)
    l_gastos = df_viagem['Consumo Estimado'].sum()  # soma dos litros previstos para todas as viagens

    # detecta a primeira viagem crítica
    viagem_critica = df_viagem[df_viagem["Combustivel Final"] <= 5].head(1)
    if viagem_critica.empty:
        return '<div class="alerta-box text_center"><span class="text-red">Nenhum</span> reabastecimento necessário para as viagens planejadas. </div>'

    idx_critica = viagem_critica.index[0]
    data_critica = viagem_critica["Data"].iloc[0]
    descricao_critica = viagem_critica["Itinerário"].iloc[0]

    # litros das viagens a partir da crítica (inclui a parte que já existe no tanque)
    viagens_restantes = df_viagem.loc[idx_critica:]
    litros_from_critica = viagens_restantes["Consumo Estimado"].sum()

    if modo == "full_remaining":
        litros_necessarios = litros_from_critica
    else:
        # modo = "deficit" (padrão): calcula o déficit real considerando o que já foi abastecido
        litros_necessarios = max(0.0, l_gastos - l_abastecido)

    valor_total = litros_necessarios * VALOR_MEDIO_GASOLINA_COMUM

    # formata
    data_fmt = pd.to_datetime(data_critica,format="%d/%m/%Y %H:%M:%S").strftime("%d/%m/%Y %H:%M")

    litros_fmt = f"{litros_necessarios:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    valor_fmt = f"{valor_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    texto = f"""
    <div class="alerta-box text_justify">
        Recomenda-se realizar o reabastecimento em 
        <span class="text-red">{data_fmt}</span>, durante a viagem
        <span class="text-red">'{descricao_critica}'</span>. Estima-se a necessidade de aproximadamente <span class="text-red">{litros_fmt} litros 
        (R$ {valor_fmt})</span> para garantir a conclusão de todas as viagens seguintes.
    </div>
    """

    return texto
