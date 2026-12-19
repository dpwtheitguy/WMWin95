"""Filesystem Edit popup contracts from CabinetWClass with list-view focus."""
import unittest
from unittest.mock import Mock

from win95lx.explorer.edit_commands import EditContext, edit_rows
from win95lx.shell import explorer_edit_menu as menu


# Native GetMenuItemRect on the popup HWND, relative to its upper-left corner.
# The two 9px separators occupy y=20..28 and y=97..105.
RECTS = {'undo': (3, 3, 150, 17), 'cut': (3, 29, 150, 17),
         'copy': (3, 46, 150, 17), 'paste': (3, 63, 150, 17),
         'paste-shortcut': (3, 80, 150, 17), 'select-all': (3, 106, 150, 17),
         'invert': (3, 123, 150, 17)}


class ExplorerEditMenuTests(unittest.TestCase):
    def draw(self, context, selected='undo'):
        painter, hits, owner = Mock(), [], object()
        rows = menu.draw(painter, 147, 110, edit_rows(context), selected,
                         lambda *hit: hits.append(hit), owner)
        painter.window_frame.assert_called_once_with(147, 110, 156, 143)
        self.assertEqual(hits.pop(0), (147, 110, 156, 143, ('dismiss',)))
        self.assertEqual([(x - 147, y - 110, key) for x, y, key, _ in rows],
                         [(r[0], r[1], key) for key, r in RECTS.items()])
        actions = {}
        for x, y, w, h, action in hits:
            self.assertEqual(action[:2], ('drive-edit', owner))
            key = action[2]
            self.assertEqual((x - 147, y - 110, w, h), RECTS[key])
            self.assertNotIn(key, actions)
            actions[key] = action
        for _, _, key, action in rows:
            self.assertEqual(action, actions.get(key), key)
        return set(actions)

    def test_disabled_cut_is_navigable_without_mouse_or_return_action(self):
        self.assertEqual(self.draw(EditContext(entries=4), 'cut'), {'select-all', 'invert'})

    def test_selected_item_with_no_clipboard(self):
        self.assertEqual(self.draw(EditContext(selected=1, entries=4)),
                         {'cut', 'copy', 'select-all', 'invert'})

    def test_empty_directory_and_paste_availability(self):
        self.assertEqual(self.draw(EditContext()), set())
        self.assertEqual(self.draw(EditContext(clipboard=True)), {'paste', 'paste-shortcut'})
        self.assertEqual(self.draw(EditContext(clipboard=True, destination_writable=False)), set())

    def test_native_command_letters_include_the_second_word_of_paste_shortcut(self):
        expected = dict(zip(RECTS, 'utcpsai'))
        self.assertEqual({key: menu.key_for(key) for key in RECTS}, expected)
        self.assertIsNone(menu.key_for('unknown'))
