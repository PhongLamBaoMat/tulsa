import json
from collections.abc import AsyncIterator
from datetime import datetime
from time import mktime
from typing import Any, override

from bs4 import BeautifulSoup
from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.helpers import parse_date
from tulsa.models import Blog


class RemedioIoSpider(Spider):
    def __init__(self, **kwarg: Any):
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(["https://remedio.io/wp-json/wp/v2/af_research"])

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext) -> AsyncIterator[Blog]:
        items = json.loads(await context.http_response.read())

        for entry in items:
            title = entry["title"]["rendered"]
            url = entry["link"]
            published = entry["date"]
            description = entry["excerpt"]["rendered"]

            item = Blog(url=url, title=title)
            item.description = BeautifulSoup(description, "lxml").text
            published = parse_date(published)
            if published:
                item.published = datetime.fromtimestamp(mktime(published))

            yield item
