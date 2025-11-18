from enum import Enum
from pathlib import Path

from streamlit.testing.v1 import AppTest
from streamlit.testing.v1.element_tree import Block, Button, Element


def assert_button(
    button: Button,
    label: str,
    is_disabled: bool = False,
    tooltip: str = "",
) -> None:
    assert button.label == label
    assert button.disabled == is_disabled
    assert button.help == tooltip


class BlockType(Enum):
    """
    Enum to represent the different types of blocks in Streamlit.
    Possible names are those of Streamlit elements or blocks.
    """

    POPOVER = "popover"


def get_block_by_type_and_label(
    app: AppTest, type: BlockType, label: str
) -> Element | Block | None:
    blocks_with_matching_type = app.get(type.value)
    for block in blocks_with_matching_type:
        if getattr(block.proto, type.value).label == label:
            return block
    return None


project_name = "unsold-cargo-dashboard"
project_path = next(parent for parent in Path(__file__).parents if parent.name == project_name)
admin_ui_path = project_path / "src/kpler/ui"
