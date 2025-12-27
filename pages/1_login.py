import streamlit as st

from src.utils.autentificacao import ldap_authenticate
from src.utils.dashboard_components import inject_global_css
from src.utils.sidebar import customizar_sidebar, titulos_pagina
from src.utils.dashboard_components import create_brand_header

st.set_page_config(page_title="Login", layout="centered")
inject_global_css()

create_brand_header(
    title="Gestão de Frotas"
)

customizar_sidebar()

with st.form(key="login_form", clear_on_submit=True):

    titulos_pagina(
        "Login",
        font_size="1.6em",
        text_color="#3064AD",
        icon='<i class="fas fa-lock"></i>',
    )

    username = st.text_input("Usuário")
    password = st.text_input("Senha", type="password")

    submit_login = st.form_submit_button("CONTINUAR", width="stretch")

    if submit_login:

        if not username or not password:
            st.error("Informe usuário e senha.")
        else:

            result = ldap_authenticate(username, password)

            if result:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.page_access = result

                st.switch_page("./pages/2_dashboard.py")

            else:
                st.error("Usuário ou senha inválidos.")
