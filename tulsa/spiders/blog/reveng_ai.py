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

month = {
    1: "Jan",
    2: "Feb",
    3: "Mar",
    4: "Apr",
    5: "May",
    6: "Jun",
    7: "Jul",
    8: "Aug",
    9: "Sep",
    10: "Oct",
    11: "Nov",
    12: "Dec"
}

class RevengAiSpider(Spider):
    def __init__(self, **kwarg: Any):
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(["https://reveng.ai/blog"])

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext) -> AsyncIterator[Blog]:
        items = context.selector.xpath('//ul[@class="space-y-8"]/li')
        if len(items) == 0:
            context.log.error(f"{context.request.url} | Cannot find the HTML element")
            return

        for entry in items:
            title = entry.xpath(".//h3/text()").get()
            if not title:
                context.log.error(f"{context.request.url} | Cannot find title HTML element")
                return
            url = entry.xpath(".//a/@href").get()
            if not url:
                context.log.error(f"{context.request.url} | Cannot find url HTML element")
                return
            url = urljoin(context.request.loaded_url or context.request.url, url)
            thumbnail = entry.xpath(".//img/@src").get()
            description = entry.xpath('.//p[@class="text-muted-foreground mt-2 line-clamp-2 text-sm"]/text()').get()
            published = entry.xpath('.//div[@class="text-muted-foreground mt-1 flex gap-3 text-sm"]/span/text()').get()

            item = Blog(url=url, title=title)
            if thumbnail:
                item.thumbnail = urljoin(context.request.loaded_url or context.request.url, thumbnail)
            if description:
                item.description = description
            if published:
                mon, day, year = published.split('/')
                published = parse_date(f"{month[int(mon)]} {day} {year}")
                if published:
                    item.published = datetime.fromtimestamp(mktime(published))

            yield item
