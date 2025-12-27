from random import randint

import streamlit as st
import bcrypt

from src.utils import sidebar
from src.utils.dashboard_components import inject_global_css
from src.utils.streamlit_utils import refresh_app
from src.model.database import insert_row, read_table

st.set_page_config(page_title="Motoristas e Veículos", layout="wide")

inject_global_css()
sidebar.padrao_importacao_pagina()

tab_motorista, tab_veiculo = st.tabs(tabs=['Motoristas', 'Veículos'])

with tab_motorista:
    st.subheader("Cadastro de Motoristas")

    with st.form(key="form_motorista", clear_on_submit=True):

        nome = st.text_input(label="Nome", max_chars=150)
        cpf = st.text_input(label="CPF", max_chars=11)
        cnh_tipo = st.selectbox(label="Tipo CNH", options=["Selecione...", "B", "AB"])

        submit_motorista = st.form_submit_button("Cadastrar Motorista")

        if submit_motorista:
            erros = []

            if not nome:
                erros.append("Informe o nome.")

            cpf_limpo = None
            if not cpf:
                erros.append("Informe o CPF.")
            else:
                cpf_limpo = "".join(c for c in cpf if c.isdigit())
                if len(cpf_limpo) != 11:
                    erros.append("CPF deve ter 11 dígitos numéricos.")

            if cnh_tipo == "Selecione...":
                erros.append("Selecione o tipo de CNH.")

            df_pefis = read_table('perfis')
            df_setores = read_table('setores')

            if df_pefis.empty or df_setores.empty:
                erros.append(
                    "Não foi possível concluir o cadastro do motorista no momento. "
                    "Há uma inconsistência nas configurações internas do sistema. "
                    "Por favor, entre em contato com a equipe responsável."
                )
                st.stop()
            else:
                perfl_id = int(df_pefis.iloc[0]['id'])
                setor_id = int(df_setores.iloc[0]['id'])

            if erros:
                for msg in erros:
                    st.error(msg)
                st.stop()
            else:

                password = bcrypt.hashpw(cpf.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

                novo_usuario = {
                    "nome": nome,
                    "cpf": cpf_limpo,
                    "password": password,
                    "ativo": True,
                    "perfil_id": perfl_id,
                    "setor_id": setor_id,
                    "whatsapp": f"{randint(1000, 9999)}-{randint(1000, 9999)}",
                    "email": f'{nome}@gmail.com'
                }

                try:

                    id_usuario = insert_row("usuarios", novo_usuario)

                    novo_motorista = {
                        "usuario_id": id_usuario,
                        "cnh_tipo": cnh_tipo,
                    }

                    id_motorista = insert_row("motoristas", novo_motorista)

                except Exception as e:
                    st.error(f"Ocorreu um erro inesperado ao salvar: {e}")
                else:
                    st.success("Motorista cadastrado com sucesso!")
                    refresh_app(delay=1.8)

with tab_veiculo:
    st.subheader("Cadastro de Veículos")

    with st.form(key="form_veiculo", clear_on_submit=True):

        placa = st.text_input(label="Placa", max_chars=8)
        modelo = st.text_input(label="Modelo", max_chars=30)
        ano = st.selectbox(label="Ano", options=["Selecione..."] + [i for i in range(2010, 2026)])
        consumo_medio = st.number_input(
            label="Consumo médio (km/L)",
            step=0.5,
            min_value=10.0,
            max_value=30.0,
        )

        submit_veiculo = st.form_submit_button("Cadastrar Veículo")

        if submit_veiculo:
            erros = []

            if not placa:
                erros.append("Informe a Placa.")

            if not modelo:
                erros.append("Informe o Modelo.")

            if ano == "Selecione...":
                erros.append("Selecione o ano.")

            if erros:
                for msg in erros:
                    st.error(msg)
                st.stop()
            else:
                novo_veiculo = {
                    "placa": placa,
                    "modelo": modelo,
                    "ano": ano,
                    "disponivel": True,
                    "quilometragem": 10,
                    "consumo_medio": consumo_medio
                }

                try:
                    insert_row('veiculos', novo_veiculo)
                except Exception as e:
                    st.error(f"Ocorreu um erro inesperado ao salvar: {e}")
                    st.stop()
                else:
                    st.success("Veículo cadastrado com sucesso!")
                    refresh_app(delay=1.8)