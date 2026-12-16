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
from tulsa.models import Blog


class EshardComSpider(Spider):
    def __init__(self, **kwarg: Any):
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)
        self.router._handlers_by_label["fetch_articles"] = self.fetch_articles  # pyright: ignore [reportPrivateUsage]

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(
            [Request.from_url("https://www.eshard.com/blog", label="fetch_articles")]
        )

    @staticmethod
    async def fetch_articles(context: ParselCrawlingContext):
        items = context.selector.xpath('//div[@role="listitem"]')
        if len(items) == 0:
            context.log.error(f"{context.request.url} | Cannot find the HTML element")
            return

        urls: list[str] = []
        for entry in items:
            if entry.xpath('.//div[@class="blog3_item-tag"]/text()').get() == "News":
                continue
            url = entry.xpath(".//a/@href").get()
            if not url:
                context.log.error(
                    f"{context.request.url} | Cannot find url HTML element"
                )
                return
            url = urljoin(context.request.loaded_url or context.request.url, url)
            urls.append(url)

        await context.add_requests(urls[:9])

    @staticmethod
    async def default_request_handler(
        context: ParselCrawlingContext,
    ) -> AsyncIterator[Blog]:
        data = context.selector.xpath(
            '//script[@type="application/ld+json"]/text()'
        ).get()
        if not data:
            context.log.error(
                f'{context.request.url} | Cannot find <script type="application/ld+json"> HTML element'
            )
            return
        data = json.loads(data)
        title = data["headline"]
        url = urljoin(context.request.loaded_url or context.request.url, data["url"])
        thumbnail = data["image"]
        description = context.selector.xpath(
            '//head/meta[@name="twitter:description"]/@content'
        ).get()
        published = data["datePublished"]

        item = Blog(url=url, title=title)
        item.thumbnail = thumbnail
        if description:
            item.description = description
        if published:
            published = parse_date(published)
            if published:
                item.published = datetime.fromtimestamp(mktime(published))

        yield item
