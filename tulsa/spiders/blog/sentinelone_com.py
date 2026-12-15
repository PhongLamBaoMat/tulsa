from collections.abc import AsyncIterator
from typing import Any, override
from urllib.parse import urljoin

from crawlee import Request
from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.models import Blog


class SentineloneComSpider(Spider):
    def __init__(self, **kwarg: Any):
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)
        self.router._handlers_by_label["fetch_articles"] = self.fetch_articles  # pyright: ignore [reportPrivateUsage]

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(
            [
                Request.from_url(
                    "https://www.sentinelone.com/blog/category/from-the-front-lines/",
                    label="fetch_articles",
                )
            ]
        )

    @staticmethod
    async def fetch_articles(context: ParselCrawlingContext):
        items = context.selector.xpath("//article")

        requests = [
            urljoin(
                context.request.loaded_url or context.request.url,
                entry.xpath(".//a/@href").get(),
            )
            for entry in items
        ]

        await context.add_requests(requests)

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext) -> AsyncIterator[Blog]:
        item = Blog.from_html_selector(context.selector)
        if not item:
            context.log.error(
                f"{context.request.url} | Cannot find url or title HTML element"
            )
            return

        yield item
