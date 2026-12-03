"""Observe the synthetic local catalog; not a real model and not Docker."""
import json
from catalog import load_catalog, default_lock, lock_spec, candidates
from policy import build_lock, classify_reproduction

catalog = load_catalog()
lock = build_lock('  ' + lock_spec(catalog) + '  ')
print('lock:', json.dumps(lock, ensure_ascii=False))
print('catalog lock matches parsed lock:', lock == default_lock(catalog))
for case, candidate in candidates(catalog).items():
    result = classify_reproduction(lock, candidate)
    print(json.dumps({
        'case': case,
        'candidate': candidate['name'],
        'classification': result,
    }, ensure_ascii=False))
