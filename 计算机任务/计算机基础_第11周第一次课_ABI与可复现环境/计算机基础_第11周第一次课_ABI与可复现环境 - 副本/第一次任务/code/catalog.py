"""Synthetic local teaching catalog; not a real model or container image."""
import json
from pathlib import Path

CATALOG_PATH = Path(__file__).with_name('catalog.json')


def load_catalog(path=None):
    target = Path(path) if path else CATALOG_PATH
    return json.loads(target.read_text(encoding='utf-8'))


def default_host(catalog=None):
    data = catalog if catalog is not None else load_catalog()
    return data['host']


def artifacts(catalog=None):
    data = catalog if catalog is not None else load_catalog()
    return data['artifacts']


def host_named(name, catalog=None):
    data = catalog if catalog is not None else load_catalog()
    return data['hosts'][name]
