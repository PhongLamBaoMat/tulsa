from datetime import datetime
from time import mktime
from typing import Any, override
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.helpers import parse_date
from tulsa.models import Blog


async def default_request_handler(context: ParselCrawlingContext):
    items = context.selector.xpath('//div[@class="blogs_layout"]')
    if len(items) == 0:
        context.log.error(
            f"{context.request.loaded_url or context.request.url} | Cannot find HTML element"
        )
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
        description = entry.xpath('.//div[@class="text-size-regular text-weight-light line-clamp-3"]').get()
        thumbnail = entry.xpath(".//img/@src").get()
        published = entry.xpath('.//div[@fs-list-fieldtype="date"]/text()').get()

        item = Blog(url=url, title=title)
        if description:
            item.description = BeautifulSoup(description, "lxml").text.strip()
        if thumbnail:
            item.thumbnail = thumbnail
        if published:
            published = parse_date(published)
            if published:
                item.published = datetime.fromtimestamp(mktime(published))

        yield item


class AfineComSpider(Spider):
    def __init__(self, **kwarg: Any) -> None:
        super().__init__(default_request_handler=default_request_handler, **kwarg)

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(["https://afine.com/blog/"])
