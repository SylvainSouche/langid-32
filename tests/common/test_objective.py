"""The objective is stated in one file, docs/objective.md, and repeated unchanged on every front page."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PAGES = ["README.md", "docs/README.md", "docs/models/README.md", "corpus/README.md", "training/README.md",
         "evaluation/README.md", "ci/README.md", "huggingface/README.template.md", "huggingface/model/README.md",
         "huggingface/model-b2/README.md"]


@pytest.mark.parametrize("page", PAGES)
def test_front_page_states_the_objective(page):
    text = (ROOT / page).read_text(encoding="utf-8")
    found = re.findall(r"<!-- objective: copy of docs/objective\.md -->\n(.*?)<!-- /objective -->", text, re.S)
    assert found == [(ROOT / "docs/objective.md").read_text(encoding="utf-8")]
