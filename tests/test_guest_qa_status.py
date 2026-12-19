import unittest
from guest_qa_status import parse_properties, service_exit_evidence


class ServiceEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.unit = 'win95lx-owned-test.service'
        self.fields = dict(Id=self.unit, LoadState='loaded', Result='success',
                           ExecMainCode='1', ExecMainStatus='0', MainPID='0',
                           ActiveState='active', SubState='exited',
                           ExecMainStartTimestamp='Sat 2026-12-19 04:00:00 PST',
                           ExecMainExitTimestamp='Sat 2026-12-19 04:00:02 PST')

    def accepted(self):
        return service_exit_evidence(self.fields, self.unit)['verified_service_success']

    def test_retained_success_has_real_exit_and_identity(self):
        self.assertTrue(self.accepted())
        self.fields.update(ActiveState='inactive', SubState='dead')
        self.assertTrue(self.accepted())

    def test_collected_unit_default_zero_is_not_exit_proof(self):
        self.fields.update(LoadState='not-found', ExecMainCode='0',
                           ExecMainStartTimestamp='', ExecMainExitTimestamp='',
                           ActiveState='inactive', SubState='dead')
        self.assertFalse(self.accepted())

    def test_running_failed_or_signal_exit_is_not_success(self):
        for key, value in [('MainPID', '123'), ('SubState', 'running'),
                           ('Result', 'exit-code'), ('ExecMainStatus', '90'),
                           ('ExecMainCode', '2')]:
            with self.subTest(key=key):
                before = self.fields[key]
                self.fields[key] = value
                self.assertFalse(self.accepted())
                self.fields[key] = before

    def test_other_unit_and_missing_timestamps_are_rejected(self):
        for key, value in [('Id', 'another.service'), ('ExecMainStartTimestamp', ''),
                           ('ExecMainExitTimestamp', 'n/a')]:
            with self.subTest(key=key):
                before = self.fields[key]
                self.fields[key] = value
                self.assertFalse(self.accepted())
                self.fields[key] = before

    def test_property_parser_keeps_timestamp_and_rejects_duplicate(self):
        self.assertEqual(parse_properties('Id=a.service\n\nTime=Sat 04:00 PST\n'),
                         {'Id': 'a.service', 'Time': 'Sat 04:00 PST'})
        for text in ['Id=a\nId=b\n', 'missing separator', '=value']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_properties(text)
