"""Предметная модель авиационной детали и перечисление статусов годности."""

from dataclasses import dataclass

from enum import Enum

from aircraft_parts.expections import (
    InvalidEntityError,
)

from aircraft_parts.constants import MIN_YEAR, CURRENT_YEAR


class PartStatus(Enum):
    """Допустимые статусы годности авиационной детали."""

    SERVICEABLE = "serviceable"
    IN_REPAIR = "in_repair"
    UNDER_INSPECTION = "under_inspection"
    SCRAPPED = "scrapped"


def _validate_string(value, field_name):
    if not isinstance(value, str) or (value != value.strip() or (value == "")):
        raise InvalidEntityError(
            f"Поле {field_name!r} должно быть непустой строкой без пробелов по краям, получено: {value!r}"
        )


@dataclass(frozen=True)
class AircraftPart:
    """Неизменяемая сущность авиационной детали."""

    id: str
    name: str
    category: str
    year: int
    manufacturer: str
    status: PartStatus

    def __post_init__(self):
        _validate_string(self.id, "id")
        _validate_string(self.name, "name")
        _validate_string(self.category, "category")
        _validate_string(self.manufacturer, "manufacturer")
        if not isinstance(self.year, int) or isinstance(self.year, bool) or ((self.year < MIN_YEAR) or (self.year > CURRENT_YEAR)):
            raise InvalidEntityError(
                f"Поле year должно быть целым числом от {MIN_YEAR!r} до {CURRENT_YEAR!r}, получено: {self.year!r}"
            )
        if not isinstance(self.status, PartStatus):
            raise InvalidEntityError(
                f"Поле 'status' должно быть экземпляром PartStatus, получено: {self.status!r}"
            )