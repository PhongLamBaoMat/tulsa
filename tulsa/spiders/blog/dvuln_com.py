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
from tulsa.models import Blog


class DvulnComSpider(Spider):
    def __init__(self, **kwarg: Any) -> None:
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)
        self.router._handlers_by_label["fetch_articles"] = self.fetch_articles # pyright: ignore [reportPrivateUsage]

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run([Request.from_url("https://dvuln.com/blog", label="fetch_articles")])

    @staticmethod
    async def fetch_articles(context: ParselCrawlingContext):
        urls = context.selector.xpath("//article/a/@href")
        if len(urls) == 0:
            context.log.error(f"{context.request.url} | Cannot find HTML element")
            return

        await context.add_requests(
            [
                urljoin(context.request.loaded_url or context.request.url, url.get())
                for url in urls[:4]
            ]
        )

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext) -> AsyncIterator[Blog]:
        item = Blog.from_html_selector(context.selector)
        if not item:
            context.log.error(f"{context.request.url} | Cannot find the HTML element.")
            return

        published = context.selector.xpath('//div[@class="read-head"]/p[@class="meta"]/text()').get()

        item.title = item.title.removesuffix(" | Dvuln")
        if published:
            published = parse_date(published.split("· ")[-1])
            if published:
                item.published = datetime.fromtimestamp(mktime(published))

        yield item
