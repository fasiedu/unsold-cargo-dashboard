import streamlit as st

from kpler.ui.commons.pages import AdminUiPage
from kpler.ui.commons.widgets.confirmation_dialog import open_confirmation_dialog
from kpler.ui.commons.widgets.stylable_container import stylable_container
from kpler.ui.features.my_feature.constants import item_list


class ItemListPage(AdminUiPage):

    def __init__(self) -> None:
        super().__init__(
            title="Item List",
            icon="🏭",
            url_path="item-list",
        )

    @staticmethod
    def _search_items() -> None:
        if searched_string := st.session_state.get("search_bar_text"):
            st.session_state.item_list = [
                item for item in item_list if searched_string.lower() in item.name.lower()
            ]
        else:
            st.session_state.item_list = item_list

    def _run(self) -> None:
        ItemListPage._search_items()

        background_color = st.get_option("theme.backgroundColor")
        header = stylable_container(
            key="fixed-header",
            css_styles=f"""
            {{
                position: sticky;
                top: 2.875rem;
                z-index: 999;
                background-color: {background_color};
            }}
            """,
            apply_on_border_wrapper=True,
        )
        with header:
            st.title("Item List")
            st.text_input(
                label="Search",
                placeholder="Search...",
                label_visibility="collapsed",
                key="search_bar_text",
            )

        countries_list_container = st.container()
        for item in st.session_state.item_list:
            item_container = countries_list_container.container(border=True)

            text, actions = item_container.columns(spec=[0.9, 0.1])
            text.title(item.name)

            # Open a popup with a validation message when the button is clicked
            if actions.button("View", key=f"view_item_{item.id}"):
                open_confirmation_dialog(
                    f"You are about to open a page related to {item.name}.  \n"
                    "Do you want to proceed?",
                    callback=lambda: st.write(f"This should open page related to {item.name}"),
                )
