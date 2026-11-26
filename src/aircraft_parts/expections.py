"""Исключения предметной области и каталога авиационных деталей."""


class CatalogError(Exception):
    """Базовое исключение для всех ошибок каталога."""


class InvalidEntityError(CatalogError):
    """Возникает при нарушении инвариантов сущности или передаче объекта неверного типа."""


class DuplicateIdError(CatalogError):
    """Возникает при попытке добавить деталь с уже существующим идентификатором."""

    def __init__(self, item_id):
        self.item_id = item_id
        error_text = f"Объект с таким id уже есть в каталоге: {item_id!r}"
        super().__init__(error_text)


class ItemNotFoundError(CatalogError):
    """Возникает при обращении к отсутствующему идентификатору детали."""

    def __init__(self, item_id):
        self.item_id = item_id
        error_text = f"Объекта с таким id в каталоге нет: {item_id!r}"
        super().__init__(error_text)


class UnsupportedFormatVersionError(CatalogError):
    """Возникает при загрузке документа с неподдерживаемым значением format_version."""

    def __init__(self, version):
        self.version = version
        error_text = f"Версия: {version!r} не поддерживается"
        super().__init__(error_text)


class CorruptedFileError(CatalogError):
    """Возникает при ошибке чтения, разбора JSON или нарушении структуры документа."""