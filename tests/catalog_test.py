import pytest

from aircraft_parts.catalog import PartCatalog
from aircraft_parts.expections import (
    DuplicateIdError,
    InvalidEntityError,
    ItemNotFoundError,
)


@pytest.fixture
def catalog():
    return PartCatalog()


@pytest.fixture
def filled(catalog, make_part):
    catalog.add(make_part("A1", name="Топливный насос", category="Двигатель"))
    catalog.add(make_part("A2", name="Гидравлический насос", category="Гидравлика"))
    catalog.add(make_part("A3", name="Стойка шасси", category="Шасси"))
    catalog.add(make_part("A4", name="Лопатка турбины", category="Двигатель"))
    return catalog


def ids(parts):
    return [part.id for part in parts]


def test_add_and_get(catalog, make_part):
    part = make_part("A1")
    catalog.add(part)
    assert catalog.get("A1") is part
    assert "A1" in catalog
    assert "A2" not in catalog
    assert len(catalog) == 1


def test_add_not_a_part_is_rejected(catalog):
    with pytest.raises(InvalidEntityError):
        catalog.add("не деталь")
    assert len(catalog) == 0


def test_duplicate_id_is_rejected(catalog, make_part):
    first = make_part("A1")
    catalog.add(first)
    with pytest.raises(DuplicateIdError) as info:
        catalog.add(make_part("A1", name="Другое"))
    assert info.value.item_id == "A1"
    assert len(catalog) == 1
    assert catalog.get("A1") is first


def test_remove(catalog, make_part):
    part = make_part("A1")
    catalog.add(part)
    assert catalog.remove("A1") is part
    assert "A1" not in catalog
    assert len(catalog) == 0


def test_remove_missing_raises(catalog):
    with pytest.raises(ItemNotFoundError) as info:
        catalog.remove("ZZ")
    assert info.value.item_id == "ZZ"


def test_find_by_category(filled):
    assert ids(filled.find_by_category("Двигатель")) == ["A1", "A4"]
    assert filled.find_by_category("Нет такой") == []


@pytest.mark.parametrize("query", ["насос", "НАСОС", "Насос"])
def test_find_by_name_ignores_case(filled, query):
    assert ids(filled.find_by_name(query)) == ["A1", "A2"]


def test_search_result_is_a_copy(filled):
    result = filled.find_by_name("насос")
    result.clear()
    assert len(filled) == 4
    assert ids(filled.find_by_name("насос")) == ["A1", "A2"]


def test_iteration_follows_insertion_order(catalog, make_part):
    for part_id in ["A3", "A1", "A2"]:
        catalog.add(make_part(part_id))
    assert ids(catalog) == ["A3", "A1", "A2"]
