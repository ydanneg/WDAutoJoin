import json
import unittest

from wd_autojoin.app import BANNER_SIZE, banner_position, keep_banner_visible


class OverlayPositionTests(unittest.TestCase):
    def test_default_is_centered_below_entire_card_row(self):
        bounds = (100, 50, 1920, 1080)
        cards = (500, 300, 1000, 600)
        x, y = banner_position(bounds, cards)
        self.assertEqual(x + BANNER_SIZE[0] // 2, 850)
        self.assertEqual(y, 658)

    def test_saved_drag_position_survives_json_and_follows_game_window(self):
        saved = json.loads(json.dumps({'overlay_offset': [-350, 700]}))
        cards = (500, 300, 1000, 600)
        self.assertEqual(banner_position((100, 50, 1920, 1080), cards,
                                         saved['overlay_offset']), (-250, 750))
        self.assertEqual(banner_position((300, 150, 1920, 1080), cards,
                                         saved['overlay_offset']), (-50, 850))

    def test_banner_can_be_placed_on_monitor_left_of_game(self):
        self.assertEqual(keep_banner_visible((-1500, 200), (-1920, 0, 0, 1040)),
                         (-1500, 200))

    def test_missing_monitor_or_out_of_bounds_position_stays_accessible(self):
        self.assertEqual(keep_banner_visible((-2000, -100), (0, 0, 1920, 1040)), (0, 0))
        self.assertEqual(keep_banner_visible((1910, 1030), (0, 0, 1920, 1040)),
                         (1920 - BANNER_SIZE[0], 1040 - BANNER_SIZE[1]))


if __name__ == '__main__':
    unittest.main()
