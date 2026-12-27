"""
Checks how messages rendered by the Zulip server are shown in ZT.

markdown_test_cases.json is an unmodified copy of the server's
zerver/tests/fixtures/markdown_test_cases.json.
markdown_expected.json has the text and links that ZT shows for each case.
"""

import json
from pathlib import Path
from typing import Any, Dict

import pytest
import pytz
from bs4 import BeautifulSoup
from pytest_mock import MockerFixture
from urwid.util import decompose_tagmarkup

from zulipterminal.ui_tools.messages import MessageBox


MODULE = "zulipterminal.ui_tools.messages"

SERVER_URL = "https://chat.zulip.zulip"

DATA_DIR = Path(__file__).parent / "data"

SERVER_HTML = {
    test_case["name"]: test_case["expected_output"]
    for test_case in json.loads(
        (DATA_DIR / "markdown_test_cases.json").read_text(encoding="utf-8")
    )["regular_tests"]
}
EXPECTED = json.loads((DATA_DIR / "markdown_expected.json").read_text(encoding="utf-8"))


def test_every_server_case_has_expected_output() -> None:
    assert set(EXPECTED) == set(SERVER_HTML)


@pytest.mark.parametrize("name", SERVER_HTML)
def test_soup2markup_server_case(mocker: MockerFixture, name: str) -> None:
    mocker.patch(MODULE + ".get_localzone", return_value=pytz.utc)
    soup = BeautifulSoup(SERVER_HTML[name], "lxml").find(name="body")
    metadata: Dict[str, Any] = dict(
        server_url=SERVER_URL,
        message_links=dict(),
        time_mentions=list(),
        bq_len=0,
    )

    markup, message_links, _ = MessageBox.soup2markup(soup, metadata)

    text, _ = decompose_tagmarkup(markup)
    assert {"text": text, "links": list(message_links)} == EXPECTED[name]
