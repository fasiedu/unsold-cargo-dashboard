from typing import Any


class AdmUIException(Exception):
    def __init__(
        self, note: str, private_log_messages: list[str] | None = None, *args: Any, **kwargs: Any
    ) -> None:
        super().__init__(note, *args, **kwargs)
        self.private_log_messages = private_log_messages or []


class AdmUIUserException(AdmUIException):
    pass


class UndefinedSessionStateError(AdmUIException):
    def __init__(self, key: str) -> None:
        super().__init__(note=f"Session state empty at {key}")
