import unittest
from policy import build_lock, classify_reproduction

SPEC = (
    'linux_x86_64|cp39|cp39;'
    'libc.so.6=2.31,libm.so.6=2.31,libvision.so.1=1.4.0;'
    'MODEL_HOME=/opt/models,LD_LIBRARY_PATH=/opt/workshop/lib'
)
LOCK = {
    'os_arch': 'linux_x86_64',
    'python_tag': 'cp39',
    'abi_tag': 'cp39',
    'libs': {
        'libc.so.6': '2.31',
        'libm.so.6': '2.31',
        'libvision.so.1': '1.4.0',
    },
    'env': {
        'MODEL_HOME': '/opt/models',
        'LD_LIBRARY_PATH': '/opt/workshop/lib',
    },
}


def candidate(**overrides):
    item = {
        'name': 'candidate',
        'os_arch': LOCK['os_arch'],
        'python_tag': LOCK['python_tag'],
        'abi_tag': LOCK['abi_tag'],
        'libs': dict(LOCK['libs']),
        'env': dict(LOCK['env']),
        'isolation': 'isolated',
        'leaked_host_paths': [],
    }
    item.update(overrides)
    return item


class Public(unittest.TestCase):
    def test_build_plain(self):
        self.assertEqual(build_lock(SPEC), LOCK)

    def test_build_whitespace(self):
        self.assertEqual(build_lock('  ' + SPEC + '  '), LOCK)

    def test_build_invalid(self):
        invalid = [
            '',
            '   ',
            'linux_x86_64|cp39|cp39;libc.so.6=2.31',
            'linux_x86_64|cp39|cp39;libc.so.6=2.31;MODEL_HOME=/opt/models;extra',
            'linux_x86_64|cp39;libc.so.6=2.31;MODEL_HOME=/opt/models',
            'linux_x86_64||cp39;libc.so.6=2.31;MODEL_HOME=/opt/models',
            'linux_x86_64|cp39|cp39;libc.so.6=;MODEL_HOME=/opt/models',
            'linux_x86_64|cp39|cp39;libc.so.6=2.31;MODEL_HOME=',
        ]
        for spec in invalid:
            with self.subTest(spec=spec):
                with self.assertRaises(ValueError):
                    build_lock(spec)

    def test_reproduced(self):
        self.assertEqual(classify_reproduction(LOCK, candidate()), 'reproduced')

    def test_lock_mismatch(self):
        self.assertEqual(
            classify_reproduction(LOCK, candidate(os_arch='macosx_arm64')),
            'lock-mismatch',
        )
        extra_lib = dict(LOCK['libs'])
        extra_lib['libfoo.so.1'] = '1.0.0'
        self.assertEqual(
            classify_reproduction(LOCK, candidate(libs=extra_lib)),
            'lock-mismatch',
        )
        missing_key = dict(LOCK['env'])
        missing_key.pop('MODEL_HOME')
        self.assertEqual(
            classify_reproduction(LOCK, candidate(env=missing_key)),
            'lock-mismatch',
        )

    def test_host_drift(self):
        changed = dict(LOCK['libs'])
        changed['libvision.so.1'] = '1.5.0'
        self.assertEqual(
            classify_reproduction(LOCK, candidate(libs=changed)),
            'host-drift',
        )
        moved = dict(LOCK['env'])
        moved['MODEL_HOME'] = '/tmp/models'
        self.assertEqual(
            classify_reproduction(LOCK, candidate(env=moved)),
            'host-drift',
        )
        empty = dict(LOCK['env'])
        empty['MODEL_HOME'] = ''
        self.assertEqual(
            classify_reproduction(LOCK, candidate(env=empty)),
            'host-drift',
        )

    def test_isolation_missing(self):
        self.assertEqual(
            classify_reproduction(LOCK, candidate(isolation='unpacked-host')),
            'isolation-missing',
        )
        self.assertEqual(
            classify_reproduction(LOCK, candidate(leaked_host_paths=['/usr/lib/host'])),
            'isolation-missing',
        )

if __name__ == '__main__':
    unittest.main()
