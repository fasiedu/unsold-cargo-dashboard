import streamlit as st

from kpler.ui.commons.home import MainPage
from kpler.ui.features.my_feature.page import ItemListPage


def create_sidebar() -> None:
    pages = [
        MainPage(),
        ItemListPage(),
    ]

    for page in pages:
        st.page_link(page=page, icon=page.icon)
