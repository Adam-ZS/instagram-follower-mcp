import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from playwright.async_api import async_playwright

import follower_mcp as app


class Review(unittest.IsolatedAsyncioTestCase):
    def test_exports(self):
        with tempfile.TemporaryDirectory(dir=".") as tmp, patch.dict(os.environ, IG_EXPORT_DIR=tmp):
            for index, name in enumerate(["sample_one", "sample_two", "sample_one"]):
                data = [{"string_list_data": [{"value": name}]}]
                (Path(tmp) / f"followers_{index}.json").write_text(json.dumps(data))
            (Path(tmp) / "following.json").write_text(
                '{"relationships_following":[{"title":"sample_two"}]}')
            self.assertEqual(app.review_export("ONE")["handles"], ["sample_one"])
            self.assertEqual(app.review_export(offset=1)["handles"], [])
            with self.assertRaises(ValueError):
                app.review_export(limit=101)

    def test_validation(self):
        self.assertEqual(app.fold("رِيـم"), "ريم")
        for value in ["../file", "a/b", "a..b", "a,b", ""]:
            with self.assertRaises(ValueError):
                app.handle(value)

    async def test_blocked(self):
        with patch.dict(os.environ, IG_ALLOW_REMOVE="0"):
            with self.assertRaises(ValueError):
                await app.remove_follower("sample", "REMOVE @sample")
        with patch.dict(os.environ, IG_ALLOW_REMOVE="1", IG_ACCOUNT="owner"):
            with self.assertRaises(ValueError):
                await app.remove_follower("sample", "REMOVE @other")

    async def test_stdio(self):
        config = StdioServerParameters(command=sys.executable, args=["-m", "follower_mcp"])
        async with stdio_client(config) as channels, ClientSession(*channels) as client:
            await client.initialize()
            tools = (await client.list_tools()).tools
            self.assertEqual(len(tools), 6)
            result = await client.call_tool("remove_follower", {"username":"test","confirmation":""})
            self.assertTrue(result.isError)


HTML = """<meta charset="utf-8"><a>Edit profile</a>
<div role="dialog"><h1>Followers</h1><input placeholder="Search">
<div><a href="/sample/">sample</a><span>رِيـم</span>
<button>Follow</button><button id="remove" onclick="document.querySelector('#prompt').hidden=false">Remove</button></div>
<div><a href="/mutual/">mutual</a><button>Remove</button></div></div>
<div role="dialog" id="prompt" hidden><h2>Remove follower?</h2>
<p>Instagram won't tell sample they were removed from your followers.</p>
<button onclick="document.querySelector('#remove').textContent='Removed';this.parentNode.hidden=true">Remove</button></div>"""


class Browser(unittest.IsolatedAsyncioTestCase):
    async def test_mock_list(self):
        with patch.dict(os.environ, IG_ACCOUNT="owner", IG_ALLOW_REMOVE="1"):
            async with async_playwright() as pw:
                browser = await pw.firefox.launch()
                page = await browser.new_page()
                await page.route("**/*", lambda route: route.fulfill(content_type="text/html", body=HTML))
                await page.goto("https://www.instagram.com/owner/")
                with patch.object(app, "page", page):
                    await app.search_followers("sample")
                    self.assertEqual((await app.review_loaded("ريم"))["matches_in_loaded_rows"], 1)
                    self.assertEqual((await app.review_loaded())["matches_in_loaded_rows"], 1)
                    with self.assertRaises(ValueError):
                        await app.remove_follower("mutual", "REMOVE @mutual")
                    result = await app.remove_follower("sample", "REMOVE @sample")
                    self.assertEqual(result["status"], "removed")
                await browser.close()
