"""A taskbar hit list must travel with its own menu boundary, not Root's."""
import unittest
from types import SimpleNamespace

try:
    import cairo
    import gi
    gi.require_version('Gtk', '3.0')
    from win95lx.shell.taskbar_layer import TaskbarLayer
except (ImportError, ValueError) as error:
    TaskbarLayer = None
    IMPORT_ERROR = str(error)
else:
    IMPORT_ERROR = ''


class FakeArea:
    def __init__(self):
        self.queued = 0

    def queue_draw(self):
        self.queued += 1


class FakeShell:
    def __init__(self, start_open=True):
        self.width, self.height = 800, 600
        self.display_preferences = SimpleNamespace(dpi=96, palette=3)
        self.taskbar_auto = SimpleNamespace(visible=True)
        self.state = SimpleNamespace(start_open=start_open)
        self.start_context = None
        self.font = object()
        self.area = FakeArea()
        # A crowded desktop has many more Root hits than the layer prefix.
        self.hits = [(0, 0, 1, 1, ('desktop', i)) for i in range(20)]
        self.menu_hit_start = len(self.hits)
        self.taskbar_input = False
        self.fail_render = False

    def menu_origin(self):
        return 0, 100

    def start_layout(self):
        return SimpleNamespace(width=150, height=450)

    def submenu_geometry(self):
        return ()

    def draw_taskbar(self, painter, width, height):
        self.hits.extend(((0, 572, 56, 28, ('start',)),
                          (740, 572, 60, 28, ('clock',))))

    def startmenu(self, painter):
        self.hits.extend((0, 100+20*i, 150, 20, ('menu', i)) for i in range(9))
        if self.fail_render:
            # A rendering failure must not install layer metadata on Root.
            self.menu_hit_start = 999
            raise RuntimeError('controlled renderer failure')

    def submenu_draw(self, painter):
        pass


def layer_for(shell):
    layer = SimpleNamespace(shell=shell, surface=None, origin=(0, 0), hits=[],
                            menu_hit_start=0, sync_calls=[])
    layer.get_size = lambda: (800, 600)
    layer.sync = lambda **options: layer.sync_calls.append(options)
    return layer


@unittest.skipIf(TaskbarLayer is None, 'GTK/Cairo runtime unavailable: '+IMPORT_ERROR)
class TaskbarHitOwnership(unittest.TestCase):
    def draw(self, layer):
        target = cairo.ImageSurface(cairo.FORMAT_RGB24, 800, 600)
        return TaskbarLayer.draw(layer, None, cairo.Context(target))

    def test_draw_captures_layer_boundary_and_preserves_root_metadata(self):
        shell = FakeShell()
        layer = layer_for(shell)
        root_hits = shell.hits
        root_boundary = shell.menu_hit_start
        self.draw(layer)
        self.assertEqual(layer.menu_hit_start, 2)
        self.assertEqual(layer.hits[layer.menu_hit_start][-1], ('menu', 0))
        self.assertIs(shell.hits, root_hits)
        self.assertEqual(shell.menu_hit_start, root_boundary)

    def test_closed_start_still_records_its_own_prefix(self):
        shell = FakeShell(start_open=False)
        layer = layer_for(shell)
        root_hits = shell.hits
        self.draw(layer)
        self.assertEqual(layer.menu_hit_start, 2)
        self.assertEqual(len(layer.hits), 2)
        self.assertIs(shell.hits, root_hits)
        self.assertEqual(shell.menu_hit_start, 20)

    def test_forward_uses_matching_list_boundary_and_global_coordinates(self):
        shell = FakeShell()
        layer = layer_for(shell)
        self.draw(layer)
        layer.origin = (0, 100)
        root_hits = shell.hits
        observed = {}

        def handler(area, event):
            observed.update(boundary=shell.menu_hit_start,
                            point=(event.x, event.y),
                            taskbar=shell.taskbar_input)
            # This is the menu-suffix contract consumed by Shell.press.
            return [hit[-1] for hit in shell.hits[shell.menu_hit_start:]]

        result = TaskbarLayer.forward(layer, None,
                                      SimpleNamespace(x=65, y=375), handler)
        self.assertIn(('menu', 6), result)
        self.assertEqual(observed, {'boundary': 2, 'point': (65, 475),
                                    'taskbar': True})
        self.assertIs(shell.hits, root_hits)
        self.assertEqual(shell.menu_hit_start, 20)
        self.assertFalse(shell.taskbar_input)

    def test_forward_exception_restores_root_list_and_boundary(self):
        shell = FakeShell()
        layer = layer_for(shell)
        self.draw(layer)
        root_hits = shell.hits

        def handler(*_):
            self.assertEqual(shell.menu_hit_start, 2)
            shell.menu_hit_start = 777
            raise RuntimeError('controlled input failure')

        with self.assertRaisesRegex(RuntimeError, 'controlled input failure'):
            TaskbarLayer.forward(layer, None, SimpleNamespace(x=1, y=1), handler)
        self.assertIs(shell.hits, root_hits)
        self.assertEqual(shell.menu_hit_start, 20)
        self.assertFalse(shell.taskbar_input)

    def test_draw_exception_restores_root_metadata(self):
        shell = FakeShell()
        shell.fail_render = True
        layer = layer_for(shell)
        root_hits = shell.hits
        with self.assertRaisesRegex(RuntimeError, 'controlled renderer failure'):
            self.draw(layer)
        self.assertIs(shell.hits, root_hits)
        self.assertEqual(shell.menu_hit_start, 20)


if __name__ == '__main__':
    unittest.main()
