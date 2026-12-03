import json
import sys
import tempfile
from pathlib import Path

assert sys.version_info >= (3, 9), 'Python 3.9+ required'
catalog = Path(__file__).with_name('catalog.json')
assert catalog.is_file(), 'catalog.json missing'
data = json.loads(catalog.read_text(encoding='utf-8'))
assert 'host' in data and 'artifacts' in data and 'hosts' in data
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / 'test'
    path.write_text('ok', encoding='utf-8')
    assert path.read_text(encoding='utf-8') == 'ok'
print('PASS: version, writable temp, catalog.json readable. No Docker or pip required this lesson.')
