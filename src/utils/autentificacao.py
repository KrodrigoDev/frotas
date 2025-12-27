import streamlit as st
from dotenv import load_dotenv
from ldap3 import Server, Connection, ALL
import os


load_dotenv()


def ldap_authenticate(username: str, password: str) -> bool:
    """
    Tenta autenticar via LDAP (bind). Retorna True se autenticou, False caso contrário.
    Usa configurações do .env.
    """

    LDAP_URL = os.getenv("LDAP_URL")
    LDAP_USER = os.getenv("LDAP_USER")
   
    if not username or not password:
        return False

    server = Server(host=LDAP_URL, get_info=ALL)
    try:
        # auto_bind=True vai tentar bind imediatamente; se falhar, cai no except
        with Connection(
            server,
            user=f"{LDAP_USER}{username}",
            password=password,
            auto_bind=True,
        ):
            return True
    except Exception:
        return False


def verificar_permissao():

    if "logged_in" not in st.session_state or not st.session_state.logged_in:
        st.switch_page("../modulo_frotas/pages/1_login.py")

    if "page_access" not in st.session_state or not st.session_state.page_access:
        st.error("Você não tem permissão para acessar esta página.")
        st.switch_page("../modulo_frotas/pages/1_login.py")
