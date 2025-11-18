from collections.abc import Callable

import streamlit as st

from kpler.ui.commons.widgets.actions_bar import actions_bar


@st.dialog("Are you sure?")
def open_confirmation_dialog(message: str, callback: Callable[[], None]) -> None:
    """
    This function opens a confirmation dialog with a given message and callback function.
    If the user clicks "Yes", the callback function is executed and the app is rerun.
    If the user clicks "No", the app is simply rerun without executing the callback.

    Parameters:
        message (str): The message to display in the popin.
        callback (Callable[[], None]): The function to execute if the user confirms the action.

    Returns:
        None
    """
    st.write(message)

    def cancel_button() -> None:
        if st.button("No", type="secondary"):
            st.rerun()

    def confirm_button() -> None:
        if st.button("Yes", type="primary"):
            callback()
            st.rerun()

    actions_bar([cancel_button, confirm_button])
