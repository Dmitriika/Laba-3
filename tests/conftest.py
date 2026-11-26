import pytest

from aircraft_parts.constants import MIN_YEAR
from aircraft_parts.models import AircraftPart, PartStatus


@pytest.fixture
def make_part():
    def factory(part_id="A1", **overrides):
        fields = {
            "id": part_id,
            "name": f"Деталь {part_id}",
            "category": "Двигатель",
            "year": MIN_YEAR,
            "manufacturer": "Тест",
            "status": PartStatus.SERVICEABLE,
        }
        fields.update(overrides)
        return AircraftPart(**fields)

    return factory