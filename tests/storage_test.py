import json

import pytest

from aircraft_parts.catalog import PartCatalog
from aircraft_parts.constants import FORMAT_VERSION
from aircraft_parts.expections import (
    CorruptedFileError,
    DuplicateIdError,
    UnsupportedFormatVersionError,
)
from aircraft_parts.storage import parts_to_document


def make_catalog(make_part, *ids):
    catalog = PartCatalog()
    for part_id in ids:
        catalog.add(make_part(part_id))
    return catalog


def test_saved_file_has_format_version(tmp_path, make_part):
    path = tmp_path / "catalog.json"
    make_catalog(make_part, "A1").save(path)
    document = json.loads(path.read_text(encoding="utf-8"))
    assert document["format_version"] == FORMAT_VERSION


def test_round_trip(tmp_path, make_part):
    original = make_catalog(make_part, "A3", "A1", "A2")
    path = tmp_path / "catalog.json"
    original.save(path)

    loaded = PartCatalog()
    loaded.load(path)

    assert list(loaded) == list(original)
    assert [part.id for part in loaded] == ["A3", "A1", "A2"]


@pytest.mark.parametrize(
    "text", ["", "это не json", '{"format_version": 1, "items": [']
)
def test_corrupted_json_is_rejected(tmp_path, text):
    path = tmp_path / "bad.json"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(CorruptedFileError):
        PartCatalog().load(path)


def test_unknown_version_is_rejected(tmp_path):
    path = tmp_path / "future.json"
    path.write_text(json.dumps({"format_version": 2, "items": []}), encoding="utf-8")
    with pytest.raises(UnsupportedFormatVersionError) as info:
        PartCatalog().load(path)
    assert info.value.version == 2


def broken_second_record(document):
    document["items"][1]["year"] = "2020"


def duplicate_record(document):
    document["items"].append(document["items"][0])


def unsupported_version(document):
    document["format_version"] = 2


@pytest.mark.parametrize(
    "damage, error",
    [
        (broken_second_record, CorruptedFileError),
        (duplicate_record, DuplicateIdError),
        (unsupported_version, UnsupportedFormatVersionError),
    ],
)
def test_failed_load_does_not_change_catalog(tmp_path, make_part, damage, error):
    document = parts_to_document([make_part("B1"), make_part("B2")])
    damage(document)
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(document), encoding="utf-8")

    catalog = make_catalog(make_part, "K1", "K2")
    before = list(catalog)

    with pytest.raises(error):
        catalog.load(path)

    assert list(catalog) == before
    assert "B1" not in catalog