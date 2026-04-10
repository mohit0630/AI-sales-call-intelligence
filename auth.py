import streamlit as st
import hashlib
import json
import os

USERS_FILE = "data/users.json"

DEFAULT_USERS = {
    "admin": {
        "password": hashlib.sha256("admin123".encode()).hexdigest(),
        "role": "manager",
        "name": "Admin Manager"
    },
    "rep1": {
        "password": hashlib.sha256("rep123".encode()).hexdigest(),
        "role": "rep",
        "name": "Sales Rep 1"
    }
}


def init_users():
    os.makedirs("data", exist_ok=True)
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, "w") as f:
            json.dump(DEFAULT_USERS, f, indent=2)


def load_users():
    init_users()
    with open(USERS_FILE, "r") as f:
        return json.load(f)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def verify_login(username: str, password: str) -> dict:
    users = load_users()
    if username in users:
        if users[username]["password"] == hash_password(password):
            return {
                "username": username,
                "role":     users[username]["role"],
                "name":     users[username]["name"]
            }
    return {}


def login_page():
    st.markdown("""
    <style>
    .login-wrap {
        max-width: 380px;
        margin: 80px auto 0;
        padding: 40px;
        background: #0D1117;
        border: 1px solid #1C2128;
        border-radius: 8px;
    }
    .login-logo {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 1.3rem;
        font-weight: 600;
        color: #E6EDF3;
        letter-spacing: 3px;
        text-align: center;
        margin-bottom: 6px;
    }
    .login-sub {
        font-size: 0.75rem;
        color: #484F58;
        text-align: center;
        margin-bottom: 32px;
        letter-spacing: 1px;
        text-transform: uppercase;
    }
    .login-label {
        font-family: 'IBM Plex Mono', monospace;
        font-size: 0.65rem;
        color: #484F58;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-bottom: 6px;
    }
    .login-hint {
        font-size: 0.72rem;
        color: #484F58;
        text-align: center;
        margin-top: 20px;
        padding-top: 16px;
        border-top: 1px solid #1C2128;
        font-family: 'IBM Plex Mono', monospace;
    }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.4, 1])
    with col2:
        st.markdown("""
        <div class="login-wrap">
            <div class="login-logo">◈ CALLIQ</div>
            <div class="login-sub">Sales Intelligence Platform</div>
        </div>
        """, unsafe_allow_html=True)

        username = st.text_input(
            "Username",
            placeholder="Enter username",
            key="login_user"
        )
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter password",
            key="login_pass"
        )

        if st.button("Sign In", key="login_btn"):
            if username and password:
                user = verify_login(username, password)
                if user:
                    st.session_state["user"]         = user
                    st.session_state["logged_in"]    = True
                    st.session_state["username"]     = username
                    st.rerun()
                else:
                    st.error("Invalid credentials")
            else:
                st.error("Please enter username and password")

        st.markdown("""
        <div class="login-hint">
            Default: admin / admin123<br>
            Rep: rep1 / rep123
        </div>
        """, unsafe_allow_html=True)


def logout():
    st.session_state["logged_in"] = False
    st.session_state["user"]      = {}
    st.rerun()


def get_current_user() -> dict:
    return st.session_state.get("user", {})


def is_manager() -> bool:
    return get_current_user().get("role") == "manager"