import asyncio
from datetime import datetime, time, timedelta
from typing import TypedDict, cast

import httpx
import pandas
from dotenv import load_dotenv

# news_email and news_feed read their environment variables as soon as they are imported
load_dotenv()

from news_email import Email
from news_feed import NewsFeed

SEND_TIME = time(hour=8)


class Person(TypedDict):
    name: str
    email: str
    interest: str


class ExcelFile:
    def __init__(self, filepath: str) -> None:
        self.filepath = filepath

    def get_data(self) -> list[Person]:
        df = pandas.read_excel(self.filepath)
        return cast(list[Person], df.to_dict(orient="records"))


async def main() -> None:
    """Sends the daily news every day at SEND_TIME, until the process is stopped."""
    while True:
        next_run = next_occurrence(SEND_TIME)
        print(f"[main] next send scheduled at {next_run:%Y-%m-%d %H:%M}")

        await asyncio.sleep((next_run - datetime.now().astimezone()).total_seconds())
        await send_daily_news()


async def send_daily_news() -> None:
    """Emails every person in people.xlsx the latest news about their interest."""
    people = ExcelFile("people.xlsx").get_data()
    feeds = await fetch_feeds({person["interest"] for person in people})
    emails = build_news_emails(people, feeds)
    sent_count = await send_emails(emails)

    print(f"[main] {sent_count}/{len(people)} emails sent")


async def fetch_feeds(interests: set[str]) -> dict[str, str | BaseException]:
    """Fetches the news text once per interest, at most 2 requests at a time.
    A failed fetch maps to its exception, so it doesn't stop the other interests."""
    feeds = [NewsFeed.from_interest(interest) for interest in interests]
    semaphore = asyncio.Semaphore(2)

    async with httpx.AsyncClient() as client:
        results = await asyncio.gather(
            *(feed.get(client, semaphore) for feed in feeds), return_exceptions=True
        )

    return {feed.interest: result for feed, result in zip(feeds, results, strict=True)}


def build_news_emails(
    people: list[Person], feeds: dict[str, str | BaseException]
) -> list[Email]:
    """Builds one email per person with the news about their interest.
    People whose feed failed are logged and get no email."""
    emails = []

    for person in people:
        feed = feeds[person["interest"]]

        if isinstance(feed, BaseException):
            print(f"[main] no email for {person['email']}: {feed!r}")
            continue

        emails.append(
            Email(
                receiver=person["email"],
                subject=f"Your {person['interest']} news for today!",
                body=f"Hi {person['name']},\n\nSee what's on about {person['interest']} today.\n\n{feed}",
            )
        )

    return emails


async def send_emails(emails: list[Email]) -> int:
    """Sends the emails at most 2 at a time, logs the failed ones and returns
    how many were sent."""
    semaphore = asyncio.Semaphore(2)
    results = await asyncio.gather(
        *(email.send(semaphore) for email in emails), return_exceptions=True
    )

    for email, result in zip(emails, results, strict=True):
        if isinstance(result, BaseException):
            print(f"[main] email to {email.receiver} not sent: {result!r}")

    return sum(not isinstance(result, BaseException) for result in results)


def next_occurrence(send_time: time) -> datetime:
    """Returns the next moment at send_time: today if it hasn't passed yet,
    otherwise tomorrow."""
    now = datetime.now().astimezone()
    today_run = datetime.combine(now.date(), send_time, tzinfo=now.tzinfo)

    return today_run if today_run > now else today_run + timedelta(days=1)


if __name__ == "__main__":
    asyncio.run(main())
