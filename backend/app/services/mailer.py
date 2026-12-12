import logging
from typing import Protocol

logger = logging.getLogger("app.mailer")


class Mailer(Protocol):
    def send(self, *, to: str, subject: str, body: str) -> None: ...


class ConsoleMailer:
    def send(self, *, to: str, subject: str, body: str) -> None:
        logger.info("Outgoing email to=%s subject=%r\n%s", to, subject, body)
