# We can't put this in the pages folder as it would appear as
# an empty page in the streamlit app
import abc
import os
from typing import Literal

import streamlit as st
from streamlit.logger import get_logger
from streamlit.navigation.page import StreamlitPage

from kpler.ui.exception import AdmUIException, AdmUIUserException


access_logger = get_logger("access_log")


class AdminUiPage(abc.ABC, StreamlitPage):

    def __init__(
        self,
        title: str,
        icon: str,
        url_path: str,
        default: bool = False,
    ) -> None:
        super().__init__(
            page=lambda: self.run(),
            title=title,
            icon=icon,
            url_path=url_path,
            default=default,
        )

    @staticmethod
    def _get_session_id() -> str:
        """Get the active AppSession's session_id. This was retrieved from streamlit source code"""
        from streamlit.runtime.scriptrunner import get_script_run_ctx

        ctx = get_script_run_ctx()
        if ctx is None:
            # This is only None when running "python myscript.py" rather than
            # "streamlit run myscript.py". In which case the session ID doesn't
            # matter and can just be a constant, as there's only ever "session".
            return "dontcare"
        else:
            return ctx.session_id

    def log(self, level: int, message: str) -> None:
        logger = st.logger.get_logger(self.title)
        logger.log(level, f"[{self._get_session_id()}] {message}")

    @abc.abstractmethod
    def _run(self) -> None:
        raise NotImplementedError

    def _access_log(self, message_type: Literal["start", "end"]) -> None:
        # This likely need to be enriched with user info in the future
        access_logger.info(
            f"Access {message_type}: {self.title} session ID: {self._get_session_id()}"
        )

    def handle_error(self, exception: AdmUIException, user_error: int) -> None:
        logger = st.logger.get_logger("root")

        message = str(exception)
        if user_error:
            logger.error(f"[{self._get_session_id()}] {message}")
        else:
            logger.exception(f"[{self._get_session_id()}] {message}")
            message = f"""An error occurred, please contact the S&D team and provide them with
             these information:

            Error: {exception}
            Session ID: {self._get_session_id()}
            Page: {self.title}
            Parameters: {st.query_params.to_dict()}
            Version: {os.environ.get('ENV_APP_VERSION', 'N/A')}
            """
        st.error(message)
        for additional_message in exception.private_log_messages:
            logger.error(f"[{self._get_session_id()}] {additional_message}")

    def run(self) -> None:
        self._access_log(message_type="start")
        try:
            self._run()
        except AdmUIUserException as e:
            self.handle_error(e, user_error=True)
        except AdmUIException as e:
            self.handle_error(e, user_error=False)
        except Exception as e:
            self.handle_error(AdmUIException(str(e)), user_error=False)
        self._access_log(message_type="end")
