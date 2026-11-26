from aircraft_parts.models import AircraftPart

from aircraft_parts.expections import (
    InvalidEntityError,
    DuplicateIdError,
    InvalidEntityError,
    ItemNotFoundError,
)

from aircraft_parts.storage import (
    parts_to_document,
    write_document,
    read_document,
    parts_from_document,
)


class PartCatalog:
    """Каталог авиационных деталей. Порядок итерации соответствует порядку добавления."""

    def __init__(self):
        self._items = {}

    def add(self, item: AircraftPart) -> None:
        """Добавляет деталь в каталог."""
        if not isinstance(item, AircraftPart):
            raise InvalidEntityError(
                f"{item!r} не является экземпляром детали"
            )
        if item.id in self._items:
            raise DuplicateIdError(
                item.id
            )
        self._items[item.id] = item

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._items

    def get(self, item_id: str) -> AircraftPart:
        """Возвращает деталь по ID."""
        if item_id in self._items:
            return self._items[item_id]
        raise ItemNotFoundError(item_id)

    def remove(self, item_id: str) -> AircraftPart:
        """Удаляет и возвращает деталь по ID."""
        if item_id in self._items:
            return self._items.pop(item_id)
        raise ItemNotFoundError(item_id)

    def __iter__(self):
        """Итерирует детали в порядке добавления по снимку каталога."""
        items_copy = []
        for item in self._items.values():
            items_copy.append(item)
        for item in items_copy:
            yield item

    def find_by_category(self, category: str):
        """Ищет детали по подстроке категории без учёта регистра; возвращает новый список."""
        new_category = []
        for items in self._items.values():
            if category.casefold() in items.category.casefold():
                new_category.append(items)
        return new_category

    def find_by_name(self, query: str):
        """Ищет детали по подстроке названия без учёта регистра; возвращает новый список."""
        new_category = []
        for item in self._items.values():
            if query.casefold() in item.name.casefold():
                new_category.append(item)
        return new_category

    def save(self, path: str) -> None:
        """Сохраняет каталог в JSON с полем format_version."""
        document = parts_to_document(self)
        write_document(document, path)

    def load(self, path: str) -> None:
        """Атомарно загружает каталог из JSON; при ошибке текущее состояние не меняется."""
        document = read_document(path)
        document = parts_from_document(document)
        new_items = {}
        for item in document:
            new_items[item.id] = item
        self._items = new_items
