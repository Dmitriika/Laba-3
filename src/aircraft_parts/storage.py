import json

from aircraft_parts.models import AircraftPart, PartStatus

from aircraft_parts.expections import CorruptedFileError, InvalidEntityError, UnsupportedFormatVersionError, \
    DuplicateIdError

from aircraft_parts.constants import FORMAT_VERSION, SUPPORTED_VERSIONS

from aircraft_parts.constants import PART_KEYS, DOCUMENT_KEYS


def part_to_dict(part: AircraftPart) -> dict:
    """Преобразует деталь в словарь для JSON."""
    return {
        'id': part.id,
        'name': part.name,
        'category': part.category,
        'year': part.year,
        'manufacturer': part.manufacturer,
        'status': part.status.value,
    }


def part_from_dict(data: dict) -> AircraftPart:
    """Восстанавливает и валидирует деталь из словаря."""
    if not isinstance(data, dict):
        raise CorruptedFileError(
            f"{data!r} не словарь"
        )
    missing = PART_KEYS - data.keys()
    extra = data.keys() - PART_KEYS
    if len(missing) > 0 or len(extra) > 0:
        raise CorruptedFileError(
            f"Неверный набор полей записи: не хватает {sorted(missing)}, лишние {sorted(extra)}"
        )
    try:
        status = PartStatus(data['status'])
    except ValueError:
        raise CorruptedFileError(
            f"Неизвестный статус детали: {data['status']!r}"
        )
    try:
        part = AircraftPart(
            data['id'],
            data['name'],
            data['category'],
            data['year'],
            data['manufacturer'],
            status,
        )
    except InvalidEntityError as exc:
        raise CorruptedFileError(
            f"Некорректная запись детали {data['id']!r}: {exc}"
        )from exc
    return part


def parts_to_document(parts):
    """Собирает JSON-документ с format_version и списком деталей."""
    items = []
    for part in parts:
        items.append(part_to_dict(part))
    return {'format_version': FORMAT_VERSION, 'items': items}


def parts_from_document(document: dict):
    """Проверяет документ и возвращает список деталей."""
    if not isinstance(document, dict):
        raise CorruptedFileError(
            f"{document!r} не являеться словарём"
        )
    if 'format_version' not in document:
        raise CorruptedFileError(
            "В документе нет ключа format_version"
        )
    if not isinstance(document['format_version'], int) or isinstance(document['format_version'], bool):
        raise CorruptedFileError(
            f"Поле format_version должно быть целым числом, получено: {document['format_version']!r}"
        )
    if document['format_version'] not in SUPPORTED_VERSIONS:
        raise UnsupportedFormatVersionError(document['format_version'])
    if 'items' not in document:
        raise CorruptedFileError(
            "В документе нет ключа items"
        )
    if not isinstance(document['items'], list):
        raise CorruptedFileError(
            f"{document['items']} не являеться списком"
        )
    missing = DOCUMENT_KEYS - document.keys()
    extra = document.keys() - DOCUMENT_KEYS
    if len(missing) > 0 or len(extra) > 0:
        raise CorruptedFileError(
            f"Неверный набор ключей документа: не хватает {sorted(missing)}, лишние {sorted(extra)}"
        )
    result = []
    id_parts = set()
    for part in document['items']:
        part = part_from_dict(part)
        if part.id in id_parts:
            raise DuplicateIdError(part.id)
        id_parts.add(part.id)
        result.append(part)
    return result


def write_document(document: dict, path: str) -> None:
    """Записывает документ в JSON-файл (UTF-8)."""
    with open(path, 'w', encoding='utf-8') as file:
        json.dump(document, file, ensure_ascii=False, indent=3)


def read_document(path: str) -> dict:
    """Читает и разбирает JSON-файл (UTF-8)."""
    with open(path, 'r', encoding='utf-8') as file:
        try:
            document = json.load(file)
        except json.JSONDecodeError as exc:
            raise CorruptedFileError(
                f"Файл {path} не является корректным JSON: {exc}"
            )from exc
        except UnicodeDecodeError as exc:
            raise CorruptedFileError(
                f"Файл {path} не в кодировке UTF-8: {exc}"
            )from exc
    return document
