import pytest

from aircraft_parts.constants import CURRENT_YEAR, MIN_YEAR
from aircraft_parts.expections import InvalidEntityError
from aircraft_parts.models import PartStatus


def test_valid_part_is_created(make_part):
    part = make_part("A1", name="Топливный насос")
    assert part.id == "A1"
    assert part.name == "Топливный насос"
    assert part.year == MIN_YEAR
    assert part.status is PartStatus.SERVICEABLE


@pytest.mark.parametrize("field", ["id", "name", "category", "manufacturer"])
@pytest.mark.parametrize("bad", ["", "   ", " x", "x ", None, 5])
def test_bad_string_field_is_rejected(make_part, field, bad):
    with pytest.raises(InvalidEntityError):
        make_part(**{field: bad})


@pytest.mark.parametrize(
    "year", [MIN_YEAR - 1, CURRENT_YEAR + 1, "2020", 2020.0, True, None]
)
def test_bad_year_is_rejected(make_part, year):
    with pytest.raises(InvalidEntityError):
        make_part(year=year)