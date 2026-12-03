import unittest
from policy import parse_runtime, classify_compatibility

HOST = {
    'os_arch': 'linux_x86_64',
    'python_tag': 'cp39',
    'abi_tag': 'cp39',
    'libs': ['libc.so.6', 'libm.so.6', 'libpthread.so.0'],
    'env': {'MODEL_HOME': '/opt/models', 'LD_LIBRARY_PATH': '/opt/workshop/lib'},
}

class Public(unittest.TestCase):
    def test_parse_plain(self):
        self.assertEqual(
            parse_runtime('linux_x86_64|cp39|cp39'),
            ('linux_x86_64', 'cp39', 'cp39'),
        )

    def test_parse_whitespace(self):
        self.assertEqual(
            parse_runtime('  linux_x86_64|cp39|cp39  '),
            ('linux_x86_64', 'cp39', 'cp39'),
        )

    def test_parse_invalid(self):
        for spec in ['', '   ', 'linux_x86_64|cp39', 'linux_x86_64|cp39|cp39|extra', 'linux_x86_64||cp39']:
            with self.subTest(spec=spec):
                with self.assertRaises(ValueError):
                    parse_runtime(spec)

    def test_compatible(self):
        artifact = {
            'os_arch': 'linux_x86_64',
            'python_tag': 'cp39',
            'abi_tag': 'cp39',
            'libs': ['libc.so.6', 'libm.so.6'],
            'env': {'MODEL_HOME': 'required'},
        }
        self.assertEqual(classify_compatibility(artifact, HOST), 'compatible')

    def test_abi_mismatch(self):
        artifact = {
            'os_arch': 'macosx_arm64',
            'python_tag': 'cp39',
            'abi_tag': 'cp39',
            'libs': ['libc.so.6'],
            'env': {'MODEL_HOME': 'required'},
        }
        self.assertEqual(classify_compatibility(artifact, HOST), 'abi-mismatch')

    def test_missing_library(self):
        artifact = {
            'os_arch': 'linux_x86_64',
            'python_tag': 'cp39',
            'abi_tag': 'cp39',
            'libs': ['libc.so.6', 'libfoo.so.1'],
            'env': {'MODEL_HOME': 'required'},
        }
        self.assertEqual(classify_compatibility(artifact, HOST), 'missing-library')

    def test_env_missing(self):
        missing_key = {
            'os_arch': 'linux_x86_64',
            'python_tag': 'cp39',
            'abi_tag': 'cp39',
            'libs': ['libc.so.6'],
            'env': {'MODEL_HOME': 'required', 'WORKSHOP_TOKEN': 'required'},
        }
        empty_value_host = dict(HOST)
        empty_value_host['env'] = {'MODEL_HOME': '', 'LD_LIBRARY_PATH': '/opt/workshop/lib'}
        needs_home = {
            'os_arch': 'linux_x86_64',
            'python_tag': 'cp39',
            'abi_tag': 'cp39',
            'libs': ['libc.so.6'],
            'env': {'MODEL_HOME': 'required'},
        }
        self.assertEqual(classify_compatibility(missing_key, HOST), 'env-missing')
        self.assertEqual(classify_compatibility(needs_home, empty_value_host), 'env-missing')

if __name__ == '__main__':
    unittest.main()
