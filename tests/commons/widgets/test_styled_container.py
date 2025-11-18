import unittest
from unittest.mock import MagicMock, patch

from kpler.ui.commons.widgets import stylable_container


class TestStyledContainer(unittest.TestCase):
    @patch("streamlit.container")
    def test_create_styled_container(self, mock_container: MagicMock) -> None:
        # Arrange
        mock_html = MagicMock()
        mock_container.return_value.html = mock_html
        style_id = "test_style_id"
        style = "test_style"

        # Act
        result = stylable_container.stylable_container(style_id, style)

        # Assert
        mock_container.assert_called_once()
        actual = mock_html.call_args[0][0].replace(" ", "").replace("\n", "")
        assert (
            actual
            == f"""
                <style>
                    div[data-testid=\"stVerticalBlock\"]:has(> div > div > span.{style_id}) {style}
                </style>
                <span class ="{style_id}"></span>
            """.replace(
                " ", ""
            ).replace(
                "\n", ""
            )
        )
        self.assertEqual(result, mock_container.return_value)
