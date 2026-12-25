from datetime import datetime
import json
from time import mktime
from typing import Any, override
from urllib.parse import urljoin

from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.helpers import parse_date
from tulsa.models import Blog


class LumenComSpider(Spider):
    def __init__(self, **kwarg: Any) -> None:
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(["https://lumen.com/bin/blog/blog-index.json"])

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext):
        items = json.loads(await context.http_response.read())

        for entry in items:
            if entry.get("blogAuthor", "") != "Black Lotus Labs":
                continue
            title = entry["title"]
            if title == "":
                continue
            url = entry["url"]
            if url == "":
                continue
            url = urljoin(context.request.loaded_url or context.request.url, url)
            description = entry["description"]
            thumbnail = entry["image"]
            published = entry["blogPublishedDate"]

            item = Blog(url=url, title=title)
            if description != "":
                item.description = description
            if thumbnail != "":
                item.thumbnail = urljoin(
                    context.request.loaded_url or context.request.url, thumbnail
                )
            if published != "":
                published = parse_date(published)
                if published:
                    item.published = datetime.fromtimestamp(mktime(published))

            yield item
