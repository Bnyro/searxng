# SPDX-License-Identifier: AGPL-3.0-or-later
"""SearchBare is a plain, minimalist way to search the web."""

import typing as t

from searx.exceptions import SearxEngineAPIException
from searx.result_types import EngineResults
from searx.utils import extr
from searx.network import get

if t.TYPE_CHECKING:
    from searx.search.processors import OnlineParams
    from searx.extended_types import SXNG_Response

about = {
    "website": "https://searchbare.com",
    "official_api_documentation": None,
    "use_official_api": False,
    "require_api_key": False,
    "results": "JSON",
}
categories: list[str] = None  # type: ignore[reportAssignmentType]

BareCateg = t.Literal["web", "images"]
bare_categ: BareCateg = None  # type: ignore[reportAssignmentType]


base_url = "https://searchbare.com"


def setup(_: dict[str, t.Any]):
    if bare_categ not in t.get_args(BareCateg):
        raise ValueError("invalid category: %s" % bare_categ)


def _get_app_id() -> str:
    resp = get(base_url)
    if app_id := extr(resp.text, "const appId = \"", "\";"):
        return app_id

    raise SearxEngineAPIException("failed to extract app id")


def request(query: str, params: "OnlineParams"):
    app_id = _get_app_id()
    params["url"] = f"{base_url}/api/apps/{app_id}/functions/search"

    params["json"] = {"query": query, "type": bare_categ, "batch": 1}
    params["method"] = "POST"


def response(resp: "SXNG_Response") -> EngineResults:
    res = EngineResults()

    results: list[dict[str, str]] = resp.json()["results"]  # type: ignore[reportAny]

    for result in results:
        if bare_categ == "web":
            res.add(
                res.types.MainResult(
                    url=result["url"],
                    title=result["title"],
                    content=result["description"],
                )
            )
        elif bare_categ == "images":
            res.add(
                res.types.Image(
                    url=result["source_url"],
                    title=result["title"],
                    img_src=result["image"],
                    thumbnail_src=result["thumbnail"],
                    resolution=f"{result['width']}x{result['height']}",
                )
            )

    return res
