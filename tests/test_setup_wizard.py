import unittest
from win95lx.control_panel.deb_package import DebInfo
from win95lx.control_panel.setup_wizard import SetupWizard

class SetupWizardTests(unittest.TestCase):
    def setUp(self):
        self.w = SetupWizard(DebInfo('app','1','all','','','digest',10))
    def ready(self):
        self.w.next(); self.w.next(); self.w.reviewed('service-plan')
    def test_navigation_and_explicit_install(self):
        self.assertFalse(self.w.can_back); self.w.next(); self.assertTrue(self.w.can_back)
        self.w.next(); self.assertFalse(self.w.can_install)
        with self.assertRaises(ValueError): self.w.start()
        self.w.reviewed('service-plan'); self.assertEqual(self.w.start(),'service-plan')
        with self.assertRaises(ValueError): self.w.start()
    def test_back_invalidates_review(self):
        self.ready(); self.w.back(); self.w.next(); self.assertFalse(self.w.can_install)
    def test_cancel_before_start(self):
        self.w.request_cancel(); self.assertEqual(self.w.page,'cancelled')
        with self.assertRaises(ValueError): self.w.next()
    def test_cancel_waits_for_service(self):
        self.ready(); self.w.start(); self.w.progress('downloading'); self.w.request_cancel()
        self.assertTrue(self.w.busy); self.assertEqual(self.w.page,'cancelling')
        self.w.completed('cancelled','No software changed.'); self.assertFalse(self.w.busy)
    def test_no_cancel_during_database_changes(self):
        self.ready(); self.w.start(); self.w.progress('installing'); self.w.progress('downloading')
        self.assertFalse(self.w.can_cancel)
        with self.assertRaises(ValueError): self.w.request_cancel()
    def test_terminal_result(self):
        for state in ('done','failed'):
            self.setUp(); self.ready(); self.w.start(); self.w.completed(state,'Result')
            self.assertEqual(self.w.page,'finished'); self.assertFalse(self.w.can_install)
    def test_invalid_service_result(self):
        with self.assertRaises(ValueError): self.w.completed('done','Premature')
        self.ready(); self.w.start()
        with self.assertRaises(ValueError): self.w.progress('imaginary')
