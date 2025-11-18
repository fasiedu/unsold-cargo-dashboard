# WARNING: THIS IS A FORK FROM STREAMLIT-EXTRA WITH A FIX FOR OUR USE CASE

from __future__ import annotations

from typing import TYPE_CHECKING

import streamlit as st


if TYPE_CHECKING:
    from streamlit.delta_generator import DeltaGenerator


def stylable_container(
    key: str, css_styles: str | list[str], apply_on_border_wrapper: bool = False
) -> DeltaGenerator:
    """
    Insert a container into your app which you can style using CSS.
    This is useful to style specific elements in your app.

    Args:
        key (str): The key associated with this container.
        This needs to be unique since all styles will be
            applied to the container with this key.
        css_styles (str | List[str]): The CSS styles to apply to the container elements.
            This can be a single CSS block or a list of CSS blocks.
        apply_on_border_wrapper (bool): Whether to apply the CSS styles
        to the <div data-testid="stVerticalBlockBorderWrapper">

    Returns:
        DeltaGenerator: A container object.
        Elements can be added to this container using either the 'with'
            notation or by calling methods directly on the returned object.
    """
    if isinstance(css_styles, str):
        css_styles = [css_styles]

    style_text = """
<style>
"""

    css_selector = f'div[data-testid="stVerticalBlock"]:has(> div > div > span.{key})'
    if apply_on_border_wrapper:
        css_selector += (
            ', div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > div > div > div > span.'
            + key
            + ")"
        )

    for style in css_styles:
        style_text += f"""

div[data-testid="stVerticalBlock"]:has(> div > div > span.{key}) {style}

"""

    style_text += f"""
    </style>

<span class="{key}"></span>
"""

    container = st.container()
    container.html(style_text)
    return container
