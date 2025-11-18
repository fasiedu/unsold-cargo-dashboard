from collections.abc import Callable
from typing import Any

from kpler.ui.commons.widgets.stylable_container import stylable_container


def actions_bar(actions: list[Callable[[], Any]]) -> None:
    """
    This function creates an action bar with the provided actions.
    The action bar is a stylable container with a specific CSS style.
    Each action in the actions list is executed within the container.

    Parameters:
        actions (list[Callable[[], Any]]): A list of callable actions.
        Each action should be a function that takes no arguments and returns any value.

    Returns:
        None
    """
    container = stylable_container(
        key="action-bars",
        css_styles="""
        {
            display: flex;
            flex-direction: row;
            justify-content: end;
            div {
                width: auto !important;
            }
        }
        """,
    )
    with container:
        for action in actions:
            action()
