from datetime import datetime
from time import mktime
from typing import Any, override
from urllib.parse import urljoin

from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.helpers import parse_date
from tulsa.models import Blog


class Irisc2ComSpider(Spider):
    def __init__(self, **kwarg: Any) -> None:
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(["https://www.irisc2.com/blog"])

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext):
        items = context.selector.xpath('//div[@class="grid md:grid-cols-2 gap-8"]/a')
        if len(items) == 0:
            context.log.error(f"{context.request.url} | Cannot find HTML element")
            return

        for entry in items:
            title = entry.xpath(".//h2/text()").get()
            if not title:
                context.log.error(
                    f"{context.request.url} | Cannot find title HTML element"
                )
                continue
            url = entry.xpath("./@href").get()
            if not url:
                context.log.error(
                    f"{context.request.url} | Cannot find url HTML element"
                )
                continue
            url = urljoin(context.request.loaded_url or context.request.url, url)
            description = entry.xpath(
                './/p[@class="text-[#0D0F12]/65 text-[15px] leading-[1.75] mb-8 flex-grow"]/text()'
            ).get()
            thumbnail = entry.xpath(".//img/@src").get()
            published = entry.xpath(
                './/span[@class="text-black/45"]/text()'
            ).get()

            item = Blog(url=url, title=title)
            if description:
                item.description = description
            if thumbnail:
                item.thumbnail = urljoin(
                    context.request.loaded_url or context.request.url, thumbnail
                )
            if published:
                published = parse_date(published)
                if published:
                    item.published = datetime.fromtimestamp(mktime(published))

            yield item
