"""Checks the hand pose maths of models.py. Run with: python tools/test_poses.py"""

import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import models  # noqa: E402


class PoseTests(unittest.TestCase):
    def test_undoing_the_use_pose_is_the_inverse_of_the_client(self):
        # The client moves the item by the pose, then by the display transform. Undone, the two together are the plain hold.
        turn, shift = models.USE_POSES['bow']
        rotation, translation = (0, -65, -8), np.array([1.5, -1.0, -5.0])
        new_rotation, new_translation = models.undo_use(models.USE_POSES['bow'], rotation, translation)
        matrix = turn @ models.display_matrix(new_rotation)
        self.assertTrue(np.allclose(matrix, models.display_matrix(rotation), atol=1e-6))
        self.assertTrue(np.allclose(turn @ new_translation + 16 * np.array(shift), translation, atol=1e-6))

    def test_the_left_hand_turn_is_its_own_mirror(self):
        for rotation in ((0, -90, 10), (0, -65, -20), (30, -50, 12)):
            twice = models.left_hand(models.left_hand(rotation))
            self.assertTrue(np.allclose(models.display_matrix(twice), models.display_matrix(rotation), atol=1e-6))

    def test_every_bow_has_a_drawn_model_that_keeps_the_hold(self):
        import armor
        armor.load('models', False)
        bows = [name for name, (kind, _, _) in models.REGISTRY.items() if kind == 'bow']
        self.assertTrue(bows)
        for name in bows:
            self.assertEqual('bow', models.motion_for(name))
            result = models.build(name)
            drawn = result.active('civilcraft:item/' + name)['display']['firstperson_righthand']
            idle = result.display()['firstperson_righthand']
            turn, shift = models.USE_POSES['bow']
            self.assertTrue(np.allclose(turn @ models.display_matrix(drawn['rotation']), models.display_matrix(idle['rotation']), atol=1e-2), name)
            self.assertEqual(idle['scale'], drawn['scale'])

    def test_the_hand_made_bow_keeps_its_hold_too(self):
        import json
        child = models.hand_made_bow_drawn('abyssal_longbow')['display']
        with open(os.path.join(models.OUT, 'abyssal_longbow.json'), encoding='utf-8') as f:
            idle = json.load(f)['display']['firstperson_righthand']
        turn, shift = models.USE_POSES['bow']
        self.assertTrue(np.allclose(turn @ models.display_matrix(child['firstperson_righthand']['rotation']),
                                    models.display_matrix(idle['rotation']), atol=1e-2))

    def test_a_helmet_head_is_carried_like_the_other_worn_pieces(self):
        import json
        import armorfinish
        expected = models.carried_hands(True)
        for name in sorted(os.listdir(armorfinish.HEAD_MODELS)):
            with open(os.path.join(armorfinish.HEAD_MODELS, name), encoding='utf-8') as f:
                display = json.load(f)['display']
            for key, view in expected.items():
                self.assertEqual(view['scale'], display[key]['scale'], name + key)
                self.assertEqual(view['translation'], [float(v) for v in display[key]['translation']], name + key)
                self.assertEqual(view['rotation'], [float(v) for v in display[key]['rotation']], name + key)

    def test_every_left_hand_in_the_models_mirrors_its_right(self):
        import io
        import contextlib
        import check_holds
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual([], check_holds.check_sides(False), out.getvalue())

    def test_the_side_check_catches_a_left_hand_that_is_not_the_mirror(self):
        import io
        import contextlib
        import check_holds
        right = {'rotation': [0, -90, 10], 'translation': [0.4, 3.0, 0.5], 'scale': [1.0] * 3}
        wrong = {'rotation': [0, 90, -10], 'translation': [-0.4, 3.0, 0.5], 'scale': [1.0] * 3}
        eye = {'rotation': [0, -65, -20], 'translation': [1.0, 2.0, -5.0], 'scale': [0.6] * 3}
        good = {'rotation': list(models.left_hand(eye['rotation'])), 'translation': eye['translation'], 'scale': eye['scale']}
        display = {'thirdperson_righthand': right, 'thirdperson_lefthand': wrong, 'firstperson_righthand': eye, 'firstperson_lefthand': good}
        check_holds.displays, real = (lambda: [('x', display)]), check_holds.displays
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(['x'], check_holds.check_sides(False))
                display['thirdperson_lefthand'] = {'rotation': [0, 90, -10], 'translation': [0.4, 3.0, 0.5], 'scale': [1.0] * 3}
                self.assertEqual([], check_holds.check_sides(False))
        finally:
            check_holds.displays = real


if __name__ == '__main__':
    unittest.main()
