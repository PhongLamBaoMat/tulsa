import json
from typing import Any, override

from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.models import Blog


class DffComSpider(Spider):
    def __init__(self, **kwarg: Any) -> None:
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(["https://df-f.com/technical-blog"])

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext):
        text = context.selector.xpath('//script[@type="application/ld+json"]/text()').get()
        if not text:
            context.log.error(f"{context.request.url} | Cannot find HTML element")
            return

        items = json.loads(text)["blogPost"]
        for entry in items:
            entry["baseURL"] = "https://df-f.com/"
            item = Blog.from_json_schema(entry)
            if not item:
                context.log.error(f"{context.request.url} | Invalid JSON schema")
                return

            yield item
