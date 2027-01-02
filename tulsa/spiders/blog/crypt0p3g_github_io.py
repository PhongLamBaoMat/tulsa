from collections.abc import AsyncIterator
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


class Cryt0p3gGithubIoSpider(Spider):
    def __init__(self, **kwarg: Any) -> None:
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(["https://crypt0p3g.github.io"])

    @staticmethod
    async def default_request_handler(
        context: ParselCrawlingContext,
    ) -> AsyncIterator[Blog]:
        items = context.selector.xpath("//article")
        if len(items) == 0:
            raise ValueError(f"Cannot find HTLM elements: {context.request.url}")

        for entry in items:
            title = entry.xpath(".//h3/a").get()
            if not title:
                context.log.error("Cannot find title HTML element")
                return
            title = BeautifulSoup(title, "lxml").text.strip()
            url = entry.xpath(".//a/@href").get()
            if not url:
                context.log.error("Cannot find url HTML element")
                return
            url = urljoin(context.request.loaded_url or context.request.url, url)
            description = entry.xpath(".//p/text()").get()
            published = entry.xpath(".//time/@datetime").get()

            item = Blog(url=url, title=title)
            if description:
                item.description = description
            if published:
                published = parse_date(published) or parse_date(f"{published}-1")
                if published:
                    item.published = datetime.fromtimestamp(mktime(published))

            yield item
