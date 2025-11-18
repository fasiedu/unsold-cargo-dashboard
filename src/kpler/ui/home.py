import os
import pathlib

import streamlit as st

from kpler.ui.commons.widgets.sidebar import create_sidebar
from kpler.ui.navigation import navigation


CURRENT_DIR = pathlib.Path(__file__).parent.resolve()

st.logo(
    str(CURRENT_DIR / "static/logo/kpler-wordmark-dark.png"),
    icon_image=str(CURRENT_DIR / "static/logo/kpler-logotype-dark.png"),
)


def is_logged_in() -> bool:
    return True


def has_access() -> bool:
    return True


def display_required_login() -> None:
    st.write("User not logged in")
    st.stop()


def display_no_access() -> None:
    st.write("You do not have access right to this Admin UI. Please contact the S&D team.")
    st.stop()


if not is_logged_in():
    display_required_login()
elif not has_access():
    display_no_access()


# Mypy is wrong, AdminUiPage inherit from StreamlitPage
pg = st.navigation(navigation, position="hidden")  # type: ignore[arg-type]

st.set_page_config(
    menu_items={"About": f"Application version: {os.environ.get('ENV_APP_VERSION', 'N/A')}"},
)

with st.sidebar:
    create_sidebar()

try:
    pg.run()
except Exception as e:
    st.error(f"Something went wrong: {str(e)}", icon=":material/error:")
