from collections.abc import AsyncIterator
from typing import Any, override
from urllib.parse import urljoin

from crawlee import Request
from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.models import Blog, Category


class DesecurityIoSpider(Spider):
    def __init__(self, **kwarg: Any) -> None:
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)
        self.router._handlers_by_label["fetch_articles"] = self.fetch_articles # pyright: ignore [reportPrivateUsage]

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(
            [
                Request.from_url(
                    "https://www.decurity.io/research", label="fetch_articles"
                )
            ]
        )

    @staticmethod
    async def fetch_articles(context: ParselCrawlingContext):
        urls = context.selector.xpath("//article/a/@href").getall()
        if len(urls) == 0:
            context.log.error(f"{context.request.url} | Cannot find HTML element")
            return

        await context.add_requests(
            [
                urljoin(context.request.loaded_url or context.request.url, url)
                for url in urls
            ]
        )

    @staticmethod
    async def default_request_handler(
        context: ParselCrawlingContext,
    ) -> AsyncIterator[Blog]:
        item = Blog.from_html_selector(context.selector)
        if not item:
            context.log.error(f"{context.request.url} | Cannot find the HTML element.")
            return
        item.title = item.title.removesuffix(" — Decurity")
        item.category = Category.Blockchain

        yield item
