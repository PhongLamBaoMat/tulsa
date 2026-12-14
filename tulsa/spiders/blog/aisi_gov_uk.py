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


class AisiGovUkSpider(Spider):
    def __init__(self, **kwarg: Any):
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)
        self.router._handlers_by_label["fetch_articles"] = self.fetch_articles  # pyright: ignore [reportPrivateUsage]

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(
            [
                Request.from_url(
                    "https://www.aisi.gov.uk/research", label="fetch_articles"
                )
            ]
        )

    @staticmethod
    async def fetch_articles(context: ParselCrawlingContext):
        items = context.selector.xpath(
            '//div[@role="listitem" and @class="work-card-wrapper w-dyn-item"]/div'
        )
        if len(items) == 0:
            context.log.error(f"{context.request.url} | Cannot find the HTML element")
            return
        requests: list[str] = []
        for entry in items[:14]:
            url = entry.xpath(".//a/@href").get()
            if not url:
                context.log.error(
                    f"{context.request.url} | Cannot find url HTML element"
                )
                return
            url = urljoin(context.request.loaded_url or context.request.url, url)
            requests.append(url)

        await context.add_requests(requests)

    @staticmethod
    async def default_request_handler(
        context: ParselCrawlingContext,
    ) -> AsyncIterator[Blog]:
        entry = context.selector.xpath("//body")
        title = entry.xpath(".//h1/text()").get()
        if not title:
            context.log.error(f"{context.request.url} | Cannot find title HTML element")
            return
        url = context.request.loaded_url or context.request.url
        published = entry.xpath('.//div[@class="breadcrumb"]/div/text()').get()
        description = entry.xpath('.//div[@class="rtf-cms w-richtext"]/p/text()').get()

        item = Blog(url=url, title=title)
        if description:
            item.description = description
        if published:
            published = parse_date(published)
            if published:
                item.published = datetime.fromtimestamp(mktime(published))

        yield item
