import json
import sys
import tempfile
from pathlib import Path

assert sys.version_info >= (3, 9), 'Python 3.9+ required'
catalog = Path(__file__).with_name('catalog.json')
lock = Path(__file__).with_name('lock.json')
assert catalog.is_file(), 'catalog.json missing'
assert lock.is_file(), 'lock.json missing'
data = json.loads(catalog.read_text(encoding='utf-8'))
assert 'lock' in data and 'candidates' in data and 'lock_spec' in data
lock_data = json.loads(lock.read_text(encoding='utf-8'))
assert lock_data == data['lock']
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / 'test'
    path.write_text('ok', encoding='utf-8')
    assert path.read_text(encoding='utf-8') == 'ok'
print('PASS: version, writable temp, catalog.json and lock.json readable. No Docker or pip required this lesson.')
