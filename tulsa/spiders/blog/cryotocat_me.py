import json
from collections.abc import AsyncIterator
from datetime import datetime
from time import mktime
from typing import Any, override
from urllib.parse import urljoin

from crawlee import Request
from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.helpers import parse_date
from tulsa.models import Blog, Category


class CryptocatMeSpider(Spider):
    def __init__(self, **kwarg: Any) -> None:
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)
        self.router._handlers_by_label["fetch_articles"] = self.fetch_articles  # pyright: ignore [reportPrivateUsage]

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(
            [
                Request.from_url(
                    "https://cryptocat.me/assets/json/contents.json",
                    label="fetch_articles",
                )
            ]
        )

    @staticmethod
    async def fetch_articles(context: ParselCrawlingContext):
        items = json.loads(await context.http_response.read())["reports"]

        await context.add_requests(
            [
                urljoin(context.request.loaded_url or context.request.url, entry["url"])
                for entry in items[:5]
            ]
        )

    @staticmethod
    async def default_request_handler(
        context: ParselCrawlingContext,
    ) -> AsyncIterator[Blog]:
        data = context.selector.xpath(
            '//script[@type="application/ld+json"]/text()'
        ).getall()
        if len(data) == 0:
            raise ValueError(f"Cannot find HTLM elements: {context.request.url}")

        for d in data:
            entry = json.loads(d)
            if entry.get("@type", "") != "Article":
                continue
            title = entry["headline"]
            url = entry["mainEntityOfPage"]
            description = entry["description"]
            thumbnail = entry["image"]
            published = parse_date(entry["datePublished"])

            item = Blog(url=url, title=title)
            item.description = description
            item.thumbnail = thumbnail
            if published:
                item.published = datetime.fromtimestamp(mktime(published))
            if "/bug_bounty/" in item.url:
                item.category = Category.BugBounty

            yield item
