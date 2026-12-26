import asyncio
import os
from datetime import UTC, datetime, timedelta
from typing import Final

import httpx


class NewsNotFound(Exception):
    pass


NewsArticle = dict[str, str]


class NewsFeed:
    API_KEY: Final = os.environ["NEWS_API_KEY"]
    BASE_URL: Final = "https://newsapi.org/v2/everything"
    DATE_FORMAT: Final = "%Y-%m-%dT%H:%M:%S"
    NEWS_NUMBER: Final = 4
    # The free NewsAPI plan exposes articles only 24 hours after publication,
    # so the window has to reach further back than one day to contain anything.
    MAX_NEWS_AGE: Final = timedelta(days=2)

    def __init__(self, interest: str, from_date: datetime, to_date: datetime) -> None:
        self.interest = interest
        self.from_date = from_date
        self.to_date = to_date

    def _build_req_params(self):
        return {
            "q": self.interest,
            "apiKey": self.API_KEY,
            "sortBy": "publishedAt",
            "language": "it",
            "from": self.from_date.strftime(self.DATE_FORMAT),
            "to": self.to_date.strftime(self.DATE_FORMAT),
        }

    @classmethod
    def from_interest(cls, interest: str):
        now = datetime.now(UTC)

        return cls(interest=interest, from_date=now - cls.MAX_NEWS_AGE, to_date=now)

    @classmethod
    def to_str(cls, articles: list[NewsArticle]) -> str:
        return "\n\n".join(
            [
                f"{article['title']}\n{article['url']}"
                for article in articles[: cls.NEWS_NUMBER]
            ]
        )

    async def get(self, client: httpx.AsyncClient, semaphore: asyncio.Semaphore) -> str:
        """Returns the latest articles about the interest as email-ready text."""
        return self.to_str(await self.fetch(client, semaphore))

    async def fetch(
        self, client: httpx.AsyncClient, semaphore: asyncio.Semaphore
    ) -> list[NewsArticle]:
        async with semaphore:
            response = await client.get(self.BASE_URL, params=self._build_req_params())
            response.raise_for_status()

            result = response.json()

            if result["totalResults"] == 0:
                raise NewsNotFound(
                    f"Non ci sono articoli per la ricerca: {self.interest}"
                )

            return result["articles"]
