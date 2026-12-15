from collections.abc import AsyncIterator
from datetime import datetime
from time import mktime
from typing import Any, override
from urllib.parse import urljoin

from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.helpers import parse_date
from tulsa.models import Blog


class JeroenguiBeSpider(Spider):
    def __init__(self, **kwarg: Any):
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(["https://jeroengui.be/blog"])

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext) -> AsyncIterator[Blog]:
        items = context.selector.xpath("//article")
        if len(items) == 0:
            context.log.error(f"{context.request.url} | Cannot find the HTML element")
            return

        for entry in items:
            title = entry.xpath(".//h2/text()").get()
            if not title:
                context.log.error(f"{context.request.url} | Cannot find title HTML element")
                return
            url = entry.xpath(".//a/@href").get()
            if not url:
                context.log.error(f"{context.request.url} | Cannot find url HTML element")
                return
            url = urljoin(context.request.loaded_url or context.request.url, url)
            description = entry.xpath('.//p[@class="mt-2 text-gray-600 dark:text-gray-400 leading-relaxed"]/text()').get()
            published = entry.xpath('.//time[@class="text-sm text-gray-500 dark:text-gray-400 font-mono"]/text()').get()

            item = Blog(url=url, title=title)
            if description:
                item.description = description
            if published:
                published = parse_date(published)
                if published:
                    item.published = datetime.fromtimestamp(mktime(published))

            yield item
