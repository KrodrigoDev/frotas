import streamlit as st

from src.utils.autentificacao import verificar_permissao

def criar_botao_navegacao(nome_pagina, caminho_pagina, icone, tipo="secondary"):
    """
    Cria um botão de navegação na barra lateral que redireciona para a página especificada.

    Args:
        nome_pagina (str): Nome a ser exibido no botão
        caminho_pagina (str): Caminho para o arquivo da página (ex: "pages/cadastro.py")
        icone (str): Ícone a ser exibido no botão
        tipo (str): Tipo do botão (primary, secondary)

    Returns:
        bool: True se o botão foi clicado, False caso contrário
    """

    pagina_atual = st.session_state.get("selected_page", "")

    tipo_botao = "primary" if pagina_atual == nome_pagina else tipo
    if st.sidebar.button(f"{icone} {nome_pagina}", use_container_width=True, type=tipo_botao):
        st.session_state.selected_page = nome_pagina
        st.switch_page(caminho_pagina)

    return False


def exibir_menu_navegacao():
    """
    Exibe o menu de navegação na barra lateral com base nas permissões do usuário.
    """
    paginas = {
        "2_dashboard": {"nome_exibicao": "Dashboard", "caminho": "pages/2_dashboard.py", "icone": ""},
        "5_cadastrar_motorista": {"nome_exibicao": "Motoristas e Veículos", "caminho": "pages/5_cadastrar_motorista_veiculo.py","icone": ""},
        "4_cadastrar_cota": {"nome_exibicao": "Cotas de Combustível", "caminho": "pages/4_cadastrar_cota.py", "icone": ""},
        "3_cadastrar_viagem": {"nome_exibicao": "Viagens e Trechos", "caminho": "pages/3_cadastrar_viagem.py", "icone": ""}
    }

    for chave_pagina, info in paginas.items():
        criar_botao_navegacao(info["nome_exibicao"], info["caminho"], info["icone"], "primary")

    st.sidebar.markdown("---")

    if st.sidebar.button("SAIR", use_container_width=True, type='secondary'):
        for key in st.session_state.keys():

            del st.session_state[key]

        st.switch_page("pages/1_login.py")

def ocultar_barra_lateral_streamlit():
    """
    Função para ocultar a barra lateral do Streamlit, utilizando CSS.
    """

    st.markdown("""
        <style>
        [data-testid="stSidebarNav"] {display: none;}
        </style>
    """, unsafe_allow_html=True)


def configurar_sidebar_marca():
    """
    Exibe o logo de ALAGOAS e um separador visual na barra lateral.
    """
    st.sidebar.image("image/ALAGOAS.png")
    st.sidebar.caption('---')


def titulos_pagina(
        text,
        font_size="3.1em",
        text_color="#3064AD",
        icon=None
):
    """
    Cria um cabeçalho estilizado com texto, tamanho de fonte e ícone HTML personalizáveis.

    Parâmetros:
    - text (str): O texto a ser exibido no cabeçalho
    - font_size (str): Tamanho da fonte (padrão: "3.1em")
    - text_color (str): Cor do texto (padrão: "#3064AD")
    - bg_color (str): Cor de fundo (padrão: "#F0F2F9")
    - border_color (str): Cor da borda (padrão: "#EAEDF1")
    - icon_html (str): HTML do ícone (ex: '<i class="fas fa-balance-scale"></i>') a ser exibido antes do texto
    """
    icon_part = f"{icon} " if icon else ""
    st.markdown(
        f"""
        <h1 style='
            text-align: center;
            color: {text_color};
            font-weight: bold;
            margin: 0;
            padding: 0;
            font-size: {font_size};
            white-space: pre-line;
        '>
            {icon_part}<b>{text}</b>
        </h1>
        """,
        unsafe_allow_html=True
    )


def customizar_sidebar():
    """
    Função principal para customizar a barra lateral do Streamlit.
    """
    ocultar_barra_lateral_streamlit()
    configurar_sidebar_marca()


def padrao_importacao_pagina():
    """
    Função para definir o padrão de importação do Streamlit.
    """
    customizar_sidebar()
    exibir_menu_navegacao()
    verificar_permissao()