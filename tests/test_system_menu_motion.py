"""Logical fractional pointer movement must survive event batching at120dpi."""
import unittest
from win95lx.shell.system_menu import WindowOperation

class FractionalMotionTests(unittest.TestCase):
    def test_move_matches_coalesced_positive_and_negative_pointer_motion(self):
        for sign in(-1,1):
            with self.subTest(sign=sign):
                fine=WindowOperation.begin('move',(100,100,300,200),(100,100))
                coarse=WindowOperation.begin('move',(100,100,300,200),(100,100))
                for offset in(.8,1.6,2.4,3.2):fine.motion(100+sign*offset,100+sign*offset,(800,600))
                coarse.motion(100+sign*3.2,100+sign*3.2,(800,600))
                self.assertEqual(fine.current,coarse.current)
                self.assertEqual(fine.current[:2],(100+sign*3,100+sign*3))
    def test_size_matches_coalesced_fractional_motion_without_changing_original(self):
        bounds=(40,50,300,200)
        fine=WindowOperation.begin('size',bounds,(10,10));coarse=WindowOperation.begin('size',bounds,(10,10))
        for index in range(1,11):fine.motion(10+index*.8,10+index*.8,(800,600))
        coarse.motion(18,18,(800,600))
        self.assertEqual(fine.current,coarse.current)
        self.assertEqual(fine.current,(40,50,308,208));self.assertEqual(fine.original,bounds)
