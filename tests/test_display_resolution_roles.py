"""Display trackbar and data-label contracts for the measured IE4 layout."""
import os
from pathlib import Path
import sys
from types import SimpleNamespace as NS
import unittest
from unittest.mock import Mock, call, patch

sys.path.insert(0, os.environ.get('WIN95LX_SOURCE_ROOT', str(Path(__file__).resolve().parents[1] / 'src')))
from win95lx.control_panel import display_body, display_settings


class ResolutionRoleTests(unittest.TestCase):
    def paint(self, mode, width):
        win = NS(x=53, y=17, width=404, height=448)
        shell = NS(settings_frame=object(), pending_resolution=mode, applied_resolution=mode,
                   resolution_modes=((640, 480), (800, 600), (1280, 720)), resolution_focus=None,
                   pending_display=None, display_preferences=None, hit=Mock(), resolution_error='',
                   state=NS(active=win), _display_monitor_initial=None)
        painter = Mock()
        painter.font.width.return_value = width
        with patch.object(display_settings, 'draw_options'), patch.object(display_body, 'image') as image, \
                patch('win95lx.control_panel.display_caption.draw'), \
                patch.object(display_body, 'prepare', side_effect=AssertionError('prepare during paint')):
            display_settings.draw(painter, win, shell)
        self.assertEqual(shell.hit.call_args_list[:2], [
            call(307, 270, 74, 21, ('resolution-slider', win, 253)),
            call(307, 338, 74, 21, ('resolution-slider', win, 321))])
        return painter, image, shell.settings_frame

    def test_800_keeps_only_the_original_sheet(self):
        p, image, frame = self.paint((800, 600), 82)
        image.assert_called_once_with(p, frame, 53, 17)
        p.text.assert_not_called()
        p.fill.assert_not_called()

    def test_rows_in_exposed_groove(self):
        p, _, _ = self.paint((640, 480), 82)
        for y in (277, 345):
            for offset, role in enumerate(('ButtonShadow', 'ButtonDkShadow', 'ButtonLight', 'ButtonHilight')):
                p.fill.assert_any_call(328, y+offset, 11, 1, role)

    def test_moved_data_labels_use_measured_window_text_and_origin(self):
        p, _, _ = self.paint((1280, 720), 88)
        self.assertEqual(p.text.call_args_list, [
            call('1280 by 720 pixels', 301, 297, 'WindowText'),
            call('1280 by 720 pixels', 301, 365, 'WindowText')])

    def test_both_moved_thumbs_clip_the_shared_semantic_image(self):
        for mode, left in (((640, 480), 255), ((1280, 720), 317)):
            with self.subTest(mode=mode):
                p, paint, frame = self.paint(mode, 82)
                self.assertEqual(p.cr.rectangle.call_args_list,
                                 [call(53+left, 270, 11, 21), call(53+left, 338, 11, 21)])
                self.assertEqual(paint.call_args_list,
                                 [call(p, frame, 53, 17), call(p, frame, 53+left-275, 17),
                                  call(p, frame, 53+left-275, 85)])
                self.assertEqual(p.cr.clip.call_count, 2)
                self.assertEqual(p.cr.restore.call_count, 2)


if __name__ == '__main__':
    unittest.main()
