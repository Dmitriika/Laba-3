from datetime import date

MIN_YEAR = 2000

FORMAT_VERSION = 1

SUPPORTED_VERSIONS = (
    1,
)

CURRENT_YEAR = date.today().year

PART_KEYS = frozenset([
    'id',
    'name',
    'category',
    'year',
    'manufacturer',
    'status'
])

DOCUMENT_KEYS = frozenset([
    'format_version',
    'items'
])
