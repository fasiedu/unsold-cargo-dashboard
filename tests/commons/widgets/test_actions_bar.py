import pytest
from streamlit.testing.v1 import AppTest

from tests.helpers import assert_button, BlockType, get_block_by_type_and_label


@pytest.fixture
def running_page() -> AppTest:

    def _run_mocked_page() -> None:
        import streamlit as st

        from kpler.ui.commons.widgets.actions_bar import actions_bar

        def _popover() -> None:
            with st.popover("Action 2"):
                st.write("test")

        actions_bar(
            actions=[
                lambda: st.button("Action 1", key="action_1"),
                _popover,
            ]
        )

    running_page = AppTest.from_function(_run_mocked_page)
    running_page.run()
    return running_page


def test_action_bars(running_page: AppTest) -> None:
    action_1 = running_page.main.button("action_1")
    assert_button(action_1, label="Action 1")
    action_2 = get_block_by_type_and_label(running_page, BlockType.POPOVER, "Action 2")
    expected_popover_repr = """Block(
    type='popover',
    children={
        0: Markdown()
    }
    )""".replace(
        " ", ""
    )
    assert action_2.__repr__().replace(" ", "") == expected_popover_repr
