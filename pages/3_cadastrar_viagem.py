import json
from datetime import datetime

import streamlit as st
from psycopg2.errors import UniqueViolation
from psycopg2 import IntegrityError as PsycopgIntegrityError
from sqlalchemy.exc import IntegrityError as SAIntegrityError

from src.utils import sidebar
from src.utils.dashboard_components import inject_global_css
from src.utils.streamlit_utils import refresh_app
from src.model.viagem import insert_viagem, insert_trecho
from src.model.motorista import read_table_motorista
from src.model.database import read_table
from src.service.pontos_service import gerarponto

st.set_page_config(page_title="Viagens e Trechos", layout="wide")

inject_global_css()

sidebar.padrao_importacao_pagina()

tab_viagem, tab_rota = st.tabs(['Viagem', 'Trechos'])

with tab_viagem:
    st.subheader("Cadastro da Viagem")

    if not 'viagem_cadastrada' in st.session_state:

        with st.form(key='form_viagem'):
            itinerario = st.text_input(label='Descrição do Itinerário', max_chars=200)

            col_data, col_hora = st.columns(2)
            with col_data:
                data_saida = st.date_input("Data de Saída")

            with col_hora:
                hora_saida = st.time_input("Hora de Saída")

            col_carro, col_motorista = st.columns(2)

            with col_carro:
                df_carro = read_table('veiculos')
                df_carro['selecao_carro'] = df_carro['placa'] + ' - ' + df_carro['modelo']
                carro = st.selectbox(
                    label='Veículo (Placa e Modelo)',
                    options=['Selecione...'] + df_carro['selecao_carro'].tolist()
                )

            with col_motorista:
                df_motorista = read_table_motorista()
                motorista = st.selectbox(
                    label='Motorista',
                    options=['Selecione...'] + df_motorista['nome'].tolist()
                )

            submit_viagem = st.form_submit_button('Registrar Viagem')

            if submit_viagem:
                if not itinerario or not data_saida or not hora_saida or carro == 'Selecione...' or motorista == 'Selecione...':
                    st.error("Preencha todos os campos antes de cadastrar a viagem.")

                else:

                    try:

                        data_hora_saida = datetime.combine(data_saida, hora_saida)

                        motorista_id = df_motorista.loc[df_motorista['nome'] == motorista, 'id'].iloc[0]
                        veiculo_id = df_carro.loc[df_carro['selecao_carro'] == carro, 'id'].iloc[0]

                        df_viagem = read_table('viagens')
                        df_viagem_motorista = df_viagem[motorista_id == df_viagem['motorista_id']]
                        conflito = df_viagem_motorista[df_viagem_motorista['data_partida'] == data_hora_saida]

                        df_solicitacoes = read_table('solicitacoes')

                        if not conflito.empty:
                            st.error(
                                f"O motorista **{motorista}** já possui uma viagem cadastrada "
                                f"para **{data_hora_saida.strftime('%d/%m/%Y %H:%M')}**. "
                                "Por favor, escolha outro horário."
                            )
                        elif df_solicitacoes.empty:
                            st.error(
                                "Não foi possível concluir o cadastro da viagem no momento. "
                                "Há uma inconsistência nas configurações internas do sistema. "
                                "Por favor, entre em contato com a equipe responsável."
                            )
                            st.stop()

                        else:

                            id_viagem = insert_viagem(
                                itinerario=itinerario,
                                data_partida=data_hora_saida,
                                veiculo_id=int(veiculo_id),
                                motorista_id=int(motorista_id),
                                solicitacao_id=int(df_solicitacoes.iloc[0]['id'])
                            )

                            # Armazena o ID da viagem na sessão
                            st.session_state['viagem_id'] = id_viagem
                            st.session_state['viagem_cadastrada'] = True

                            st.success(f"Viagem cadastrada com sucesso (ID: {id_viagem}) — {itinerario}")

                            refresh_app()

                    except Exception as e:
                        st.error(f"Erro ao cadastrar viagem: {e}")
    else:
        st.warning(
            "Há trechos pendentes para a viagem cadastrada. Finalize o cadastro dos trechos para criar uma nova viagem."
        )

with tab_rota:
    if 'viagem_cadastrada' not in st.session_state:
        st.warning("Para cadastrar trechos, é necessário registrar previamente a viagem.")
        st.stop()

    # Inicializa lista de trechos caso ainda não exista
    if 'trechos' not in st.session_state:
        st.session_state['trechos'] = []

    st.subheader('Inclua os trechos que compõem a rota da viagem cadastrada.')

    col1, col2 = st.columns(2)

    with col1:

        if st.button("Adicionar Trecho", use_container_width=True):
            novo_id = len(st.session_state['trechos']) + 1
            st.session_state['trechos'].append({
                "id": novo_id,
                "local_origem": "",
                "local_destino": "",
                "lat_long_origem": "",
                "lat_long_destino": "",
                "distancia": None,
                "pontos": None
            })

    with col2:
        if st.button("Finalizar Cadastro dos Trechos", use_container_width=True):
            for key in ['viagem_id', 'viagem_cadastrada', 'trechos']:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

    # Exibe um formulário independente para cada trecho
    for i, trecho in enumerate(st.session_state['trechos']):
        st.subheader(f"Trecho {trecho['id']}")

        with st.form(key=f"form_trecho_{trecho['id']}"):
            col_origem, col_destino = st.columns(2)

            with col_origem:
                local_origem = st.text_input(f'Local de Origem do Trecho', value=trecho['local_origem'])
                lat_long_origem = st.text_input(f'Coordenadas de Origem (Latitude, Longitude)',
                                                value=trecho['lat_long_origem'])

            with col_destino:
                local_destino = st.text_input(f'Local de Destino do Trecho',
                                              value=trecho['local_destino'])
                lat_long_destino = st.text_input(f'Coordenadas de Destino (Latitude, Longitude)',
                                                 value=trecho['lat_long_destino'])

            #  Dica de como conseguir as coordenadas
            with st.expander(" Como obter as coordenadas (Google Maps)"):
                st.markdown(f"""
                Para obter as **coordenadas de latitude e longitude** corretamente (ex: `-10.123456, -36.543210`):

                1. Acesse o [Google Maps](https://www.google.com/maps).
                2. Localize o ponto exato de **origem ou destino**.
                3. Clique **com o botão direito do mouse** sobre o local.
                4. No menu que aparece, clique sobre os **números de latitude e longitude**.
                5. As coordenadas serão **copiadas automaticamente**.
                6. Cole-as no campo de **Latitude/Longitude** correspondente acima.
                """)

            submit_trecho = st.form_submit_button(f'Gerar Rota e Cadastrar Trecho {trecho["id"]}')

        if submit_trecho:
            erro_msg = "Digite corretamente as coordenadas no formato: `latitude, longitude`."

            if not local_origem or not local_destino or not lat_long_origem or not lat_long_destino:
                st.error("Preencha todos os campos antes de gerar a rota.")
            else:
                try:
                    with st.spinner("Gerando rota e cadastrando trecho..."):
                        # Conversão segura das coordenadas
                        origem_split = [float(x.strip()) for x in lat_long_origem.split(',')]
                        destino_split = [float(x.strip()) for x in lat_long_destino.split(',')]

                        if len(origem_split) != 2 or len(destino_split) != 2:
                            st.error(erro_msg)
                        else:
                            pontos, distanciaKm = gerarponto(
                                origem_split[0],
                                origem_split[1],
                                destino_split[0],
                                destino_split[1]
                            )

                            local_origem_destino = f"{local_origem} → {local_destino}"
                            viagem_id = st.session_state.get('viagem_id')

                            # --- Inserção de trecho ---
                            trecho_id = insert_trecho(
                                viagem_id=viagem_id,
                                descricao=local_origem_destino,
                                ordem=trecho["id"],
                                km_previstos=distanciaKm,
                                rotas=json.dumps(pontos)
                            )

                            # Atualiza sessão
                            st.session_state['trechos'][i].update({
                                "local_origem": local_origem,
                                "local_destino": local_destino,
                                "lat_long_origem": lat_long_origem,
                                "lat_long_destino": lat_long_destino,
                                "distancia": distanciaKm,
                                "pontos": pontos
                            })

                            st.success(
                                f"Trecho {trecho['id']} cadastrado com sucesso! Distância: **{distanciaKm} km**."
                            )

                            refresh_app(delay=1.8)

                except ValueError:
                    st.error(erro_msg)
                except (UniqueViolation, PsycopgIntegrityError, SAIntegrityError) as e:
                    st.error(
                        "Ops! Este trecho já foi cadastrado. Verifique a ordem ou os dados antes de tentar novamente."
                    )
                except Exception as e:
                    st.error(f"Erro ao gerar rota: {e}")
