import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture
def running_page() -> AppTest:

    def _open_confirmation_dialog_caller() -> None:
        import streamlit as st

        from kpler.ui.commons.widgets.confirmation_dialog import open_confirmation_dialog

        def _on_validate() -> None:
            st.session_state["popin_validated"] = True

        open_confirmation_dialog(
            "Here is a message to describe what you are about to validate", _on_validate
        )

    running_page = AppTest.from_function(_open_confirmation_dialog_caller)
    running_page.run()
    return running_page


def test_open(running_page: AppTest) -> None:
    assert (
        running_page.markdown[0].value
        == "Here is a message to describe what you are about to validate"
    )
    assert len(running_page.button) == 2


def test_cancel(running_page: AppTest) -> None:
    running_page.button[0].click().run()
    with pytest.raises(KeyError):
        running_page.session_state["popin_validated"]


def test_validate(running_page: AppTest) -> None:
    running_page.button[1].click().run()
    assert running_page.session_state["popin_validated"]
