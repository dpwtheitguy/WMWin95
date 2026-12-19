"""Prevent reintroduction of silently ignored GTK menu anchor coordinates."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('gtk_geometry_checks', Path(__file__).resolve().parents[1] / 'dev/check_gtk_geometry.py')
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


class GtkGeometryTests(unittest.TestCase):
    def test_explicit_field_assignment_is_valid(self):
        self.assertEqual(checks.inspect_source('from gi.repository import Gdk\nr=Gdk.Rectangle()\nr.x,r.y,r.width,r.height=3,21,1,1\n'), (1, []))

    def test_ignored_keyword_and_positional_arguments_are_rejected(self):
        for constructor in ('Gdk.Rectangle(x=3,y=21,width=1,height=1)', 'Gdk.Rectangle(3,21,1,1)', 'Gdk.Rectangle(**values)'):
            with self.subTest(constructor=constructor):
                self.assertEqual(checks.inspect_source(constructor), (1, [1]))

    def test_import_aliases_are_checked(self):
        self.assertEqual(checks.inspect_source('from gi.repository import Gdk as G\nG.Rectangle(x=3)\n'), (1, [2]))
        self.assertEqual(checks.inspect_source('from gi.repository.Gdk import Rectangle as Rect\nRect(3,21,1,1)\n'), (1, [2]))

    def test_unrelated_rectangle_type_is_not_a_gtk_violation(self):
        self.assertEqual(checks.inspect_source('Shape.Rectangle(x=3,y=21)'), (0, []))
