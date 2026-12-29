import csv
from pathlib import Path

import pytest

from shorts_workflow.core import add_item, analyse_csv, load_items, production_brief, set_status


def test_add_and_load_item(tmp_path):
    data = tmp_path / "items.json"
    item = add_item("First Short", "A surprising opening", path=data)
    assert item["id"] == 1
    assert load_items(data)[0]["title"] == "First Short"


def test_status_update(tmp_path):
    data = tmp_path / "items.json"
    item = add_item("First Short", path=data)
    updated = set_status(item["id"], "published", path=data)
    assert updated["status"] == "published"


def test_invalid_status(tmp_path):
    with pytest.raises(ValueError):
        set_status(1, "finished", path=tmp_path / "items.json")


def test_production_brief_contains_checklist(tmp_path):
    item = add_item("Test", path=tmp_path / "items.json")
    assert "Production checklist" in production_brief(item)


def test_csv_report(tmp_path):
    path = tmp_path / "stats.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Video title", "Views", "Likes", "Comments"])
        writer.writeheader()
        writer.writerow({"Video title": "One", "Views": "100", "Likes": "5", "Comments": "2"})
    report = analyse_csv(path)
    assert report["total_views"] == 100
    assert report["total_likes"] == 5
    assert report["top_videos"][0]["title"] == "One"
