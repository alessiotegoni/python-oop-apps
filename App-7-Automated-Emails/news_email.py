import asyncio
import os
from typing import Final

import yagmail.async_core as yagmail_async

EMAIL_PASSWORD: Final = os.environ["MY_GMAIL_PASSWORD"]
DEFAULT_SENDER: Final = os.environ["YAGMAIL_SENDER_USER"]


class EmailNotSent(Exception):
    pass


class Email:
    def __init__(
        self, *, sender: str = DEFAULT_SENDER, receiver: str, subject: str, body: str
    ) -> None:
        self.sender = sender
        self.receiver = receiver
        self.subject = subject
        self.body = body

    async def send(self, semaphore: asyncio.Semaphore) -> None:
        """Sends the email over its own SMTP connection, closed right after.
        Raises EmailNotSent when yagmail gives up after its retries."""
        async with (
            semaphore,
            yagmail_async.AsyncSMTP(
                user=self.sender, password=EMAIL_PASSWORD
            ) as client,
        ):
            result = await client.send(
                to=self.receiver, subject=self.subject, contents=self.body
            )

        # yagmail returns an empty dict on success and False once its retries run out
        if result != {}:
            raise EmailNotSent(
                f"yagmail could not deliver the email to {self.receiver}"
            )
