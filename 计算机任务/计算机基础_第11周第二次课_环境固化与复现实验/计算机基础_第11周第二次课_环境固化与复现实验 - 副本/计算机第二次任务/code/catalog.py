"""Synthetic local teaching catalog; not a real model or container image."""
import json
from pathlib import Path

CATALOG_PATH = Path(__file__).with_name('catalog.json')
LOCK_PATH = Path(__file__).with_name('lock.json')


def load_catalog(path=None):
    target = Path(path) if path else CATALOG_PATH
    return json.loads(target.read_text(encoding='utf-8'))


def default_lock(catalog=None):
    data = catalog if catalog is not None else load_catalog()
    return data['lock']


def lock_spec(catalog=None):
    data = catalog if catalog is not None else load_catalog()
    return data['lock_spec']


def candidates(catalog=None):
    data = catalog if catalog is not None else load_catalog()
    return data['candidates']


def candidate_named(name, catalog=None):
    return candidates(catalog)[name]
