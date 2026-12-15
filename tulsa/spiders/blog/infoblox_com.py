import json
from collections.abc import AsyncIterator
from datetime import datetime
from typing import Any, override
from urllib.parse import urljoin

from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.models import Blog


class InfobloxComSpider(Spider):
    def __init__(self, **kwarg: Any):
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(["https://www.infoblox.com/blog-index.json"])

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext) -> AsyncIterator[Blog]:
        items = json.loads(await context.http_response.read())["data"]

        for entry in items:
            if entry["category"] != "Infoblox Threat Intel":
                continue
            title = entry["title"]
            url = urljoin(context.request.loaded_url or context.request.url, entry["path"])
            thumbnail = entry["image"]
            thumbnail = urljoin(context.request.loaded_url or context.request.url, thumbnail)
            description = entry["description"]
            published = entry["publishedDate"]

            item = Blog(url=url, title=title)
            item.description = description
            item.thumbnail = thumbnail
            item.published = datetime.fromtimestamp(published)

            yield item
