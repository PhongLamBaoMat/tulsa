from collections.abc import AsyncIterator
from datetime import datetime
from time import mktime
from typing import Any, cast, override
from urllib.parse import urljoin

from crawlee import Request
from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.helpers import parse_date
from tulsa.models import Blog, Category


class HackenIoSpider(Spider):
    def __init__(self, **kwarg: Any) -> None:
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)
        self.router._handlers_by_label["fetch_articles"] = self.fetch_articles # pyright: ignore [reportPrivateUsage]

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(
            [
                Request.from_url(url, label="fetch_articles")
                for url in [
                    "https://hacken.io/category/case-studies/",
                    "https://hacken.io/category/reports/",
                ]
            ]
        )

    @staticmethod
    async def fetch_articles(context: ParselCrawlingContext):
        items = context.selector.xpath(
            '//li[@class="styles_articleCard__KSat6"]'
        )
        if len(items) == 0:
            context.log.error(f"{context.request.url} | Cannot find HTML element")
            return

        requests: list[Request] = []
        for entry in items:
            url = entry.xpath(".//a/@href").get()
            if not url:
                context.log.error(
                    f"{context.request.url} | Cannot find url HTML element"
                )
                continue
            url = urljoin(context.request.loaded_url or context.request.url, url)
            published = entry.xpath('.//time/@datetime').get()
            requests.append(Request.from_url(url, user_data={"published": published}))

        await context.add_requests(requests)

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext) -> AsyncIterator[Blog]:
        item = Blog.from_html_selector(context.selector)
        if not item:
            context.log.error(
                f"{context.request.url} | Cannot find url or title HTML element"
            )
            return

        published = cast(str | None, context.request.user_data.get("published")) # pyright: ignore [reportUnknownMemberType]
        if published:
            published = parse_date(published)
            if published:
                item.published = datetime.fromtimestamp(mktime(published))
        item.category = Category.Blockchain

        yield item
