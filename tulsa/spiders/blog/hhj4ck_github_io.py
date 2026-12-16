from collections.abc import AsyncIterator
from datetime import datetime
from time import mktime
from typing import Any, override
from urllib.parse import urljoin

from crawlee import Request
from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.helpers import parse_date
from tulsa.models import Blog, Category


async def default_request_handler(
    context: ParselCrawlingContext,
) -> AsyncIterator[Blog]:
    items = context.selector.xpath(
        '//div[@class="flex flex-col bg-white dark:bg-zinc-900/50 p-4 rounded-2xl corner-squircle border border-border shadow-border hover:shadow-none transition-[box-shadow,border-color] gap-4"]'
    )
    if len(items) == 0:
        context.log.error(f"{context.request.url} | Cannot find the HTML element")
        return
    for entry in items:
        url = entry.xpath(".//a/@href").get()
        if not url:
            context.log.error(f"{context.request.url} | Cannot find url HTML element")
            return
        url = urljoin(context.request.loaded_url or context.request.url, url)
        title = entry.xpath(".//h2/text()").get()
        if not title:
            context.log.error(f"{context.request.url} | Cannot find title HTML element")
            return
        description = entry.xpath(
            './/div[@class="text-muted-foreground text-pretty group-data-[view=list]/blog-posts:order-4 group-data-[view=list]/blog-posts:line-clamp-2 sm:group-data-[view=list]/blog-posts:order-none sm:group-data-[view=list]/blog-posts:col-start-2 sm:group-data-[view=list]/blog-posts:row-start-2 line-clamp-3"]/text()'
        ).get()
        published = entry.xpath(
            './/span[@class="group-data-[view=list]/blog-posts:ml-0 group-data-[view=list]/blog-posts:text-default ml-1"]/text()'
        ).get()

        item = Blog(url=url, title=title, category=Category.Blockchain)
        if description:
            item.description = description.strip()
        if published:
            published = parse_date(published)
            if published:
                item.published = datetime.fromtimestamp(mktime(published))

        yield item


class Hhj4ckGithubIoSpider(Spider):
    def __init__(self, **kwarg: Any):
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)
        self.router._handlers_by_label["fetch_articles"] = self.fetch_articles  # pyright: ignore [reportPrivateUsage]

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(
            [Request.from_url("https://hhj4ck.github.io/", label="fetch_articles")]
        )

    @staticmethod
    async def fetch_articles(context: ParselCrawlingContext):
        urls = context.selector.xpath("//li/h3/a/@href")
        if len(urls) == 0:
            context.log.error(f"{context.request.url} | Cannot find url element")
            return
        await context.add_requests(
            [
                urljoin(context.request.loaded_url or context.request.url, url.get())
                for url in urls
            ]
        )

    @staticmethod
    async def default_request_handler(
        context: ParselCrawlingContext,
    ) -> AsyncIterator[Blog]:
        item = Blog.from_html_selector(context.selector)
        if not item:
            context.log.error(
                f"{context.request.url} | Cannot find url or title HTML element"
            )
            return

        yield item
