import json
from collections.abc import AsyncIterator
from datetime import datetime
from time import mktime
from typing import Any, override

from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.helpers import parse_date
from tulsa.models import Blog


class CyberwarfareLiveSpider(Spider):
    def __init__(self, **kwarg: Any):
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(["https://cyberwarfare.live/api/blogs"])

    @staticmethod
    async def default_request_handler(
        context: ParselCrawlingContext,
    ) -> AsyncIterator[Blog]:
        items = json.loads(await context.http_response.read())["data"]
        if len(items) == 0:
            context.log.error(f"{context.request.url} | Cannot find the HTML element")
            return

        for entry in items:
            title = entry["title"]
            url = f"https://cyberwarfare.live/blogs/{entry["_id"]}"
            thumbnail = entry["cover"]
            description = entry["description"]
            published = parse_date(entry["date"])

            item = Blog(url=url, title=title)
            item.thumbnail = thumbnail
            item.description = description
            if published:
                item.published = datetime.fromtimestamp(mktime(published))

            yield item
