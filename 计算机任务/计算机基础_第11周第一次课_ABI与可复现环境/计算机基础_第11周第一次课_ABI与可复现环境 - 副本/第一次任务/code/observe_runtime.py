"""Observe the synthetic local catalog; not a real model and not Docker."""
import json
from catalog import load_catalog, default_host, artifacts, host_named
from policy import parse_runtime, classify_compatibility

catalog = load_catalog()
print('runtime spec:', parse_runtime('  linux_x86_64|cp39|cp39  '))
host = default_host(catalog)
print('host:', json.dumps({
    'name': host['name'],
    'os_arch': host['os_arch'],
    'python_tag': host['python_tag'],
    'abi_tag': host['abi_tag'],
    'libs': host['libs'],
    'env': host['env'],
}, ensure_ascii=False))
for case, artifact in artifacts(catalog).items():
    result = classify_compatibility(artifact, host)
    print(json.dumps({
        'case': case,
        'artifact': artifact['name'],
        'classification': result,
    }, ensure_ascii=False))
empty_host = host_named('workshop-linux-empty-home', catalog)
empty_result = classify_compatibility(artifacts(catalog)['compatible'], empty_host)
print(json.dumps({
    'case': 'env_empty_via_host',
    'artifact': artifacts(catalog)['compatible']['name'],
    'host': empty_host['name'],
    'classification': empty_result,
}, ensure_ascii=False))
