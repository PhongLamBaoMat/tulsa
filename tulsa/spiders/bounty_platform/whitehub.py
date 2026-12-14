import json
from datetime import datetime
from typing import Any, override

from crawlee.crawlers import ParselCrawlingContext
from crawlee.statistics import FinalStatistics

from tulsa import Spider
from tulsa.models import HacktivityBounty, Severity


class WhitehubNetSpider(Spider):
    def __init__(self, **kwarg: Any) -> None:
        super().__init__(default_request_handler=self.default_request_handler, **kwarg)

    @override
    async def run(self) -> FinalStatistics:  # pyright: ignore [reportIncompatibleMethodOverride]
        return await super().run(
            [
                "https://api.cystack.net/v2/bug-bounty/hacktivity?page=1&visibility=public",
            ]
        )

    @staticmethod
    async def default_request_handler(context: ParselCrawlingContext):
        items = json.loads(await context.http_response.read())["results"]

        for entry in items:
            title = entry["report"]["title"]
            url = f"https://whitehub.net/reports/{entry["report"]['id']}"
            published = entry["report"]["last_update"]
            awarded = entry["report"]["money_rewarded"]
            severity = entry["report"]["severity"]

            item = HacktivityBounty(url=url, title=title)
            item.awarded = awarded
            item.published = datetime.fromtimestamp(published)
            item.severity = (
                Severity(severity.lower())
                if severity and severity.lower() != "none"
                else None
            )
            if entry["org"].get("is_readable"):
                item.program = entry["org"]["name"]
            if entry["user"].get("is_public"):
                item.reporter = entry["user"]["username"]

            context.log.info(item)
            yield item
