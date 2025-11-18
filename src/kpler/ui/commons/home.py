import streamlit as st

from kpler.ui.commons.pages import AdminUiPage


class MainPage(AdminUiPage):

    def _run(self) -> None:
        st.title("Administration UI")
        st.write("Welcome!")
        st.write(
            "This UI is intended to be used internally,"
            "in order to administrate products and features owned by a crew."
            "Please use the navigation bar on the left to access the relevant service."
        )

    def __init__(self) -> None:
        super().__init__(
            title="Home",
            icon="🏠",
            url_path="",
            default=True,
        )
