"""Pure game and original sprite/state contracts; native pictures live privately."""
import random,unittest
from win95lx.apps.minesweeper import Minefield,DIFFICULTIES,GAME_MENU,HELP_MENU,counter_indices,custom_dimensions,cell_index,face_index
class MinefieldTests(unittest.TestCase):
    def test_first_click_is_safe_and_mine_count_exact(self):
        for seed in range(12):
            field=Minefield(8,8,10,random.Random(seed));field.reveal((3,3));self.assertNotIn((3,3),field.mines);self.assertEqual(len(field.mines),10);self.assertIn((3,3),field.revealed)
    def test_flags_questions_cycle_and_marks_off(self):
        field=Minefield(8,8,10);field.mark((0,0));self.assertEqual(field.flags,{(0,0)});field.mark((0,0));self.assertEqual(field.questions,{(0,0)});field.mark((0,0));self.assertFalse(field.flags|field.questions)
        field.mark((0,0),False);field.mark((0,0),False);self.assertFalse(field.flags|field.questions)
    def test_flagged_cell_cannot_be_revealed_or_start_game(self):
        field=Minefield(8,8,10);field.mark((0,0));field.reveal((0,0));self.assertEqual(field.state,'ready');self.assertFalse(field.revealed)
    def test_wrong_chord_can_explode_and_correct_flag_chord_wins(self):
        for wrong in (False,True):
            field=Minefield(2,2,1);field.state='playing';field.mines={(1,1)};field.revealed={(0,0)};field.flags={(1,0)if wrong else(1,1)};field.chord((0,0));self.assertEqual(field.state,'lost'if wrong else'won')
    def test_finished_game_blocks_new_marks_and_reveals(self):
        field=Minefield(2,2,1);field.state='lost';field.mines={(1,1)};field.reveal((0,0));field.mark((0,1));self.assertFalse(field.revealed|field.flags)
    def test_invalid_mine_counts_are_rejected(self):
        for mines in (0,4,5):
            with self.assertRaises(ValueError):Minefield(2,2,mines)
    def test_neighbors_do_not_escape_board(self):
        field=Minefield(8,8,10);self.assertEqual(len(field.neighbors((0,0))),3);self.assertEqual(len(field.neighbors((3,3))),8)
class NativeSpriteContracts(unittest.TestCase):
    def test_counter_top_down_mapping_and_clamp(self):
        self.assertEqual(counter_indices(10),(11,10,11));self.assertEqual(counter_indices(0),(11,11,11));self.assertEqual(counter_indices(-1),(0,11,10));self.assertEqual(counter_indices(-999),(0,2,2));self.assertEqual(counter_indices(99999),(2,2,2))
    def test_face_states_and_press_do_not_mutate_field(self):
        field=Minefield(8,8,10);self.assertEqual(face_index(field),4);self.assertEqual(face_index(field,(None,1)),0);self.assertEqual(face_index(field,((0,0),1)),3)
        field.state='lost';self.assertEqual(face_index(field),2);field.state='won';self.assertEqual(face_index(field),1)
    def test_cell_art_distinguishes_marks_wrong_flag_mine_and_explosion(self):
        field=Minefield(8,8,10);self.assertEqual(cell_index(field,(0,0)),0);self.assertEqual(cell_index(field,(0,0),((0,0),1)),15)
        field.flags={(0,0)};self.assertEqual(cell_index(field,(0,0)),1);field.flags.clear();field.questions={(0,0)};self.assertEqual(cell_index(field,(0,0)),2);self.assertEqual(cell_index(field,(0,0),((0,0),1)),6)
        field.state='lost';field.mines={(1,1),(2,2)};field.exploded=(1,1);field.flags={(0,0)};self.assertEqual(cell_index(field,(1,1)),3);self.assertEqual(cell_index(field,(2,2)),5);self.assertEqual(cell_index(field,(0,0)),4)
    def test_revealed_number_uses_exact_strip_frame(self):
        field=Minefield(8,8,10);field.mines={(1,1)};field.revealed={(0,0),(7,7)};self.assertEqual(cell_index(field,(0,0)),14);self.assertEqual(cell_index(field,(7,7)),15)
    def test_custom_native_clamp_and_mine_density(self):
        self.assertEqual(custom_dimensions('99','99','9999'),(30,24,667));self.assertEqual(custom_dimensions('0','0','0'),(8,8,10));self.assertEqual(custom_dimensions('8','8','999'),(8,8,49));self.assertEqual(custom_dimensions('bad','','?'),(8,8,10))
    def test_menu_structure_never_has_duplicate_or_edge_separator(self):
        for rows in (GAME_MENU,HELP_MENU):
            self.assertIsNotNone(rows[0]);self.assertIsNotNone(rows[-1]);self.assertFalse(any(a is None and b is None for a,b in zip(rows,rows[1:])))
            ids=[row[2]for row in rows if row];self.assertEqual(len(ids),len(set(ids)))
if __name__=='__main__':unittest.main()
