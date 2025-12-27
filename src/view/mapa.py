import streamlit as st
import folium
from streamlit_folium import st_folium

import hashlib

def gerar_popup_personalizado(row):
    """
    Gera um HTML personalizado para exibição no popup do ponto.
    """
    info_html = f"""
    <div style='font-size:13px'>
        <b>Itinerário:</b> {row.get('itinerario', 'N/A')}<br>
        <b>Trecho Percorido:</b> {row.get('descricao', 'Sem descrição')}<br>
        <b>Data e Hora de Saída:</b> {row.get('data_partida', 'N/A')}<br>
        <b>Ponto:</b> {row.get('tipo', 'N/A')}<br>
    </div>
    """
    return folium.Popup(info_html, max_width=300)



def gerar_cor_fixa(id_trecho):
    """
    Gera uma cor hex fixa a partir do id do trecho.
    """
    hash_object = hashlib.md5(str(id_trecho).encode())
    cor_hex = f"#{hash_object.hexdigest()[:6]}"  # usa os 6 primeiros dígitos do hash
    return cor_hex



def exibir_mapa_rotas(df_ponto):
    if df_ponto.empty:
        st.warning("Nenhum ponto disponível para exibir o mapa.")
        return

    colunas_necessarias = {"latitude", "longitude", "tipo", "id"}
    if not colunas_necessarias.issubset(df_ponto.columns):
        st.error(f"O DataFrame deve conter as colunas: {', '.join(colunas_necessarias)}")
        return

    # Centraliza o mapa no primeiro ponto
    lat_centro, lon_centro = df_ponto["latitude"].iloc[0], df_ponto["longitude"].iloc[0]
    m = folium.Map(
        location=[lat_centro, lon_centro],
        zoom_start=11,
        tiles="CartoDB Positron",
        attributionControl=False
    )

    # Cria um único cluster de markers
    from folium.plugins import MarkerCluster
    marker_cluster = MarkerCluster().add_to(m)
    df_ponto["ordem_trecho"] = df_ponto["ordem_trecho"].astype(int)

    # Loop para desenhar cada viagem
    for id_trecho in df_ponto["id"].unique():
        df_trecho = df_ponto[df_ponto["id"] == id_trecho].sort_values(['ordem_trecho',"ordem_ponto"], ascending=False)

        coords = df_trecho[["latitude", "longitude"]].dropna().values.tolist()
        if not coords:
            continue

        cor = gerar_cor_fixa(id_trecho)

        # Adiciona apenas Partida e Chegada como markers
        for tipo in ["PARTIDA", "CHEGADA"]:
            df_tipo = df_trecho[df_trecho["tipo"] == tipo]
            for _, row in df_tipo.iterrows():
                folium.Marker(
                    location=[row["latitude"], row["longitude"]],
                    popup=gerar_popup_personalizado(row),
                    icon=folium.Icon(
                        color="green" if tipo == "PARTIDA" else "red",
                        icon="info-sign"
                    )
                ).add_to(marker_cluster)

        # Adiciona PolyLine única para toda a viagem
        folium.PolyLine(
            coords,
            color=cor,
            weight=5,
            opacity=0.8,
            tooltip=f"Trecho {id_trecho}"
        ).add_to(m)

    st_folium(m, width=None, height=700)
