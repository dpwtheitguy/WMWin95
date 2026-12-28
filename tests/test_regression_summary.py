import unittest
from regression_summary import summarize


class SummaryTests(unittest.TestCase):
    def test_units_pass(self):
        self.assertEqual(summarize(dict(input_sha256={}, total=4, failed=[], errors=[], skipped=[]))['status'], 'passed')

    def test_skipped_is_not_full_pass(self):
        self.assertEqual(summarize(dict(input_sha256={}, total=4, skipped=[{}]))['status'], 'failed')

    def test_incomplete_matrix_fails_even_if_all_finished_cases_pass(self):
        self.assertEqual(summarize(dict(complete=False, rows=[dict(size='800x600', passed=True, checks=63)]))['status'], 'failed')

    def test_empty_matrix_fails(self):
        self.assertEqual(summarize(dict(complete=True, rows=[]))['status'], 'failed')

    def test_failed_size_preserved(self):
        value = summarize(dict(complete=True, rows=[dict(size='800x600', passed=False, checks=5)]))
        self.assertEqual(value['failed'], ['800x600'])

    def test_complete_matrix_counts(self):
        value = summarize(dict(complete=True, rows=[dict(size='800x600', passed=True, checks=63)]))
        self.assertEqual((value['status'], value['checks']), ('passed', 63))

    def test_unknown_schema_rejected(self):
        with self.assertRaises(ValueError):
            summarize({})

class LoaderTests(unittest.TestCase):
    def test_missing_optional_ui_runtime_is_reported_as_skip(self):
        from regression_suite import load_module
        class Loader:
            def loadTestsFromName(self,name):
                raise unittest.SkipTest('Optional GI bridge absent')
        result=unittest.TestResult()
        load_module(Loader(),'optional_ui').run(result)
        self.assertEqual(result.testsRun,1)
        self.assertEqual(len(result.skipped),1)
        self.assertEqual(result.skipped[0][1],'Optional GI bridge absent')
        self.assertEqual(result.errors,[])
