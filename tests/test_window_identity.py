"""Distinct windows must remain distinct even when every visible value matches."""
import unittest

from win95lx.shell.model import DesktopState, Window


class WindowIdentity(unittest.TestCase):
    def twins(self, count=2):
        return [Window('computer', 'My Computer') for _ in range(count)]

    def test_close_active_twin_preserves_the_other_window(self):
        first, second = self.twins()
        state = DesktopState()
        state.windows = [first, second]
        state.close()
        self.assertEqual(len(state.windows), 1)
        self.assertIs(state.windows[0], first)

    def test_cycle_identical_windows_preserves_every_identity_once(self):
        first, second, third = self.twins(3)
        state = DesktopState()
        state.windows = [first, second, third]
        state.cycle()
        self.assertEqual([id(w) for w in state.windows],
                         [id(first), id(third), id(second)])
        self.assertIs(state.active, second)

    def test_removing_specific_twin_does_not_remove_the_first(self):
        first, second = self.twins()
        windows = [first, second]
        windows.remove(second)
        self.assertIs(windows[0], first)

    def test_closed_twin_is_not_treated_as_a_live_member(self):
        first, second = self.twins()
        self.assertNotIn(second, [first])

    def test_identical_item_names_have_separate_window_selection_owners(self):
        first, second = self.twins()
        self.assertNotEqual((first, '(C:)'), (second, '(C:)'))

    def test_open_singleton_policy_still_uses_kind_and_folder(self):
        state = DesktopState()
        state.open('computer')
        original = state.active
        state.open('computer')
        self.assertEqual(len(state.windows), 1)
        self.assertIs(state.active, original)


if __name__ == '__main__':
    unittest.main()
