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


class H4cTeamSpider(Spider):
    def __init__(self, **kwarg: Any):
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(["https://h4c.team/api/posts?page=1&limit=9&status=PUBLISHED"])

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext) -> AsyncIterator[Blog]:
        items = json.loads(await context.http_response.read())["posts"]

        for entry in items:
            title = entry["title_en"]
            url = f"https://h4c.team/en/posts/{entry["id"]}"
            description = entry["content_en"][:1000]
            published = parse_date(entry["published_at"])

            item = Blog(url=url, title=title)
            item.description = description
            if published:
                item.published = datetime.fromtimestamp(mktime(published))

            yield item
