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


class StrigaAiSpider(Spider):
    def __init__(self, **kwarg: Any):
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)
        self.router._handlers_by_label["fetch_articles"] = self.fetch_articles # pyright: ignore [reportPrivateUsage]

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(
            [Request.from_url("https://www.striga.ai/research", label="fetch_articles")]
        )

    @staticmethod
    async def fetch_articles(context: ParselCrawlingContext):
        urls = context.selector.xpath('//li[@class="grid"]/a/@href')
        if len(urls) == 0:
            context.log.error(f"{context.request.url} | Cannot find url element")
            return

        await context.add_requests(
            [
                urljoin(context.request.loaded_url or context.request.url, url.get())
                for url in urls
            ]
        )

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext) -> AsyncIterator[Blog]:
        item = Blog.from_html_selector(context.selector)
        if not item:
            context.log.error(
                f"{context.request.url} | Cannot find url or title HTML element"
            )
            return
        published = context.selector.xpath('.//dd[@class="mt-1 text-foreground/80"]/text()').get()
        if published:
            published = parse_date(published)
            if published:
                item.published = datetime.fromtimestamp(mktime(published))

        yield item
