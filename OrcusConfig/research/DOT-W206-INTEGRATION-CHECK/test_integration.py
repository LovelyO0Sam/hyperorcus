import unittest
from check_integration import check_source

class HookTest(unittest.TestCase):
    def check(self, body, expected):
        self.assertEqual(check_source('def install(b): pass\ndef build():\n' + body)['status'], expected)
    def test_direct(self):
        self.check('    install(b)\n', 'DIRECT_CALL_PRESENT')
    def test_missing(self):
        self.check('    return integrate(b)\n', 'NO_DIRECT_OR_NESTED_CALL')
    def test_conditional(self):
        self.check('    if ready: install(b)\n', 'CONDITIONAL_OR_UNKNOWN')
    def test_comment(self):
        self.check('    # install(b)\n    pass\n', 'NO_DIRECT_OR_NESTED_CALL')
    def test_missing_definition(self):
        self.assertEqual(check_source('def build(): pass')['status'], 'UNKNOWN')

if __name__ == '__main__': unittest.main()
