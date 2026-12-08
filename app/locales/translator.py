import json
from functools import lru_cache
from pathlib import Path

LOCALE_DIR = Path(__file__).parent
SUPPORTED_LANGUAGES = ('en', 'hi', 'gu')


@lru_cache(maxsize=3)
def load_messages(language):
    if language not in SUPPORTED_LANGUAGES:
        language = 'en'

    file_path = LOCALE_DIR / (language + '.json')

    with file_path.open(encoding='utf-8') as file:
        return json.load(file)


def get_message(key, language='en'):
    messages = load_messages(language)

    if key in messages:
        return messages[key]

    return load_messages('en').get(key, key)
