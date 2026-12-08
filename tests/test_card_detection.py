import unittest

from PIL import Image, ImageDraw

from wd_autojoin.app import BRIGHT
from wd_autojoin.card_detection import CardWatch, detect_cards

from tests.helpers import DIM, dialog


class DetectionTests(unittest.TestCase):
    def test_select_anywhere_on_each_dim_or_bright_card_at_various_sizes(self):
        for scale in (.5, .75, 1, 1.5):
            for levels in (DIM, BRIGHT):
                image, boxes = dialog(scale, levels=levels, hover=1)
                for team, (l, t, r, b) in enumerate(boxes):
                    # Black space, emblem, top edge interior, and lower corner.
                    for x, y in ((l + 8, t + 90 * scale), ((l + r) / 2, t + 60 * scale),
                                 (l + 8, t + 4), (r - 8, b - 8)):
                        with self.subTest(scale=scale, levels=levels, team=team, position=(x, y)):
                            layout = detect_cards(image, (x, y))
                            self.assertEqual(layout.team_at(x, y), team)

    def test_reject_gaps_background_and_missing_teams(self):
        image, boxes = dialog()
        for point in ((20, 20), (940, 600), (1024, 450), (1024, 720)):
            with self.subTest(point=point), self.assertRaises(ValueError):
                detect_cards(image, point)
        ImageDraw.Draw(image).rectangle(boxes[2], fill='black')
        with self.assertRaises(ValueError):
            detect_cards(image, (820, 600))

    def test_yellow_region_cannot_replace_the_green_emblem(self):
        image, boxes = dialog()
        ImageDraw.Draw(image).rectangle(boxes[2], fill=(190, 200, 0))
        with self.assertRaises(ValueError):
            detect_cards(image, (820, 600))

    def test_window_layout_can_move_before_selection(self):
        image, _ = dialog(origin=(250, 200))
        self.assertEqual(detect_cards(image, (610, 350)).team_at(610, 350), 2)

    def test_hover_background_does_not_change_selection(self):
        image, _ = dialog(hover=1)
        layout = detect_cards(image, (1024, 680))
        self.assertEqual(layout.team_at(1024, 680), 1)
        self.assertLess(layout.emblems[1][3] - layout.emblems[1][1], 100)

    def make_watch(self, team, levels=None, scale=1):
        image, boxes = dialog(scale, levels=levels)
        l, t, r, b = boxes[team]
        position = ((l + r) // 2, (t + b) // 2)
        layout = detect_cards(image, position)
        watch = CardWatch(1, team, layout, image, position)
        return watch, image

    def test_already_available_selection_clicks_on_first_fresh_frame(self):
        for scale in (.5, 1, 1.5):
            for team in range(3):
                with self.subTest(scale=scale, team=team):
                    levels = list(DIM)
                    levels[team] = BRIGHT[team]
                    watch, image = self.make_watch(team, levels, scale)
                    self.assertTrue(watch.ready)
                    self.assertEqual(watch.observe(image.crop(watch.capture_box)), 'click')

    def test_initial_availability_is_rechecked_before_clicking(self):
        for team in range(3):
            with self.subTest(team=team):
                watch, bright = self.make_watch(team, BRIGHT)
                dim, _ = dialog()
                self.assertEqual(watch.observe(dim.crop(watch.capture_box)), 'wait')
                self.assertFalse(watch.ready)
                self.assertEqual([watch.observe(bright.crop(watch.capture_box)) for _ in range(3)],
                                 ['click'] * 3)

    def test_other_available_teams_do_not_make_selected_dim_card_ready(self):
        watch, image = self.make_watch(2, (BRIGHT[0], BRIGHT[1], DIM[2]))
        self.assertFalse(watch.ready)
        self.assertEqual(watch.observe(image.crop(watch.capture_box)), 'wait')

    def test_initial_availability_is_cleared_on_pause_or_missing_cards(self):
        for interruption in ('pause', 'missing'):
            with self.subTest(interruption=interruption):
                watch, bright = self.make_watch(2, BRIGHT)
                crop = bright.crop(watch.capture_box)
                if interruption == 'pause':
                    watch.pause()
                else:
                    self.assertEqual(watch.observe(Image.new('RGB', crop.size, 'black')), 'wait')
                self.assertFalse(watch.ready)
                self.assertEqual([watch.observe(crop) for _ in range(3)], ['click'] * 3)

    def test_watch_remembers_exact_selected_point_and_captured_window_size(self):
        for scale in (.5, 1, 1.5):
            image, boxes = dialog(scale)
            for team, (l, t, r, b) in enumerate(boxes):
                with self.subTest(scale=scale, team=team):
                    position = (l + 8, b - 8)
                    layout = detect_cards(image, position)
                    watch = CardWatch(1, team, layout, image, position)
                    self.assertEqual(watch.click_position, position)
                    self.assertEqual(watch.window_size, image.size)

    def test_waits_indefinitely_when_dim_then_clicks_on_first_bright_frame(self):
        for team in range(3):
            with self.subTest(team=team):
                watch, dim = self.make_watch(team)
                for _ in range(10):
                    self.assertEqual(watch.observe(dim.crop(watch.capture_box)), 'wait')
                bright, _ = dialog(levels=BRIGHT)
                crop = bright.crop(watch.capture_box)
                self.assertEqual([watch.observe(crop) for _ in range(3)], ['click'] * 3)

    def test_only_selected_teams_available_frame_clicks_even_for_a_brief_opening(self):
        watch, dim = self.make_watch(2)
        other, _ = dialog(levels=(BRIGHT[0], BRIGHT[1], DIM[2]))
        self.assertEqual([watch.observe(other.crop(watch.capture_box)) for _ in range(5)], ['wait'] * 5)
        bright, _ = dialog(levels=BRIGHT)
        self.assertEqual(watch.observe(bright.crop(watch.capture_box)), 'click')
        self.assertEqual(watch.observe(dim.crop(watch.capture_box)), 'wait')
        self.assertEqual(watch.observe(bright.crop(watch.capture_box)), 'click')

    def test_unsuccessful_green_attempt_retries_on_first_fresh_frame_after_cooldown(self):
        watch, _ = self.make_watch(2)
        bright, _ = dialog(levels=BRIGHT)
        crop = bright.crop(watch.capture_box)
        self.assertEqual([watch.observe(crop, now=now) for now in (100, 100.1, 100.2)],
                         ['click'] * 3)
        watch.clicked(now=100.2)
        self.assertFalse(watch.ready)
        for now in (100.25, 100.3, 100.324):
            self.assertEqual(watch.observe(crop, now=now), 'wait')
            self.assertFalse(watch.ready)
        self.assertEqual([watch.observe(crop, now=now) for now in (100.326, 100.336, 100.346)],
                         ['click'] * 3)

    def test_new_opening_does_not_wait_for_previous_attempts_retry_cooldown(self):
        for interruption in ('dim', 'missing', 'pause'):
            with self.subTest(interruption=interruption):
                watch, bright = self.make_watch(2, BRIGHT)
                crop = bright.crop(watch.capture_box)
                watch.clicked(now=100)
                if interruption == 'pause':
                    watch.pause()
                else:
                    dim, _ = dialog()
                    frame = (dim.crop(watch.capture_box) if interruption == 'dim' else
                             Image.new('RGB', crop.size, 'black'))
                    self.assertEqual(watch.observe(frame, now=100.01), 'wait')
                self.assertEqual(watch.observe(crop, now=100.02), 'click')

    def test_cards_disappearing_after_click_do_not_trigger_more_attempts(self):
        watch, bright = self.make_watch(2, BRIGHT)
        crop = bright.crop(watch.capture_box)
        watch.clicked(now=100)
        blank = Image.new('RGB', crop.size, 'black')
        self.assertEqual(watch.observe(blank, now=100.1), 'wait')
        self.assertEqual(watch.observe(blank, now=101.2), 'wait')
        self.assertEqual(watch.observe(blank, now=110.2), 'stop')

    def test_disappearing_dialog_stops_only_after_ten_seconds(self):
        watch, image = self.make_watch(2)
        blank = Image.new('RGB', image.crop(watch.capture_box).size, 'black')
        for now in (100, 100.1, 101, 105, 109.99):
            self.assertEqual(watch.observe(blank, now=now), 'wait')
        self.assertEqual(watch.observe(blank, now=110), 'stop')
        self.assertEqual(watch.remaining, 0)

    def test_returning_cards_reset_timeout_and_click_on_first_available_frame(self):
        watch, image = self.make_watch(2)
        blank = Image.new('RGB', image.crop(watch.capture_box).size, 'black')
        bright, _ = dialog(levels=BRIGHT)
        bright = bright.crop(watch.capture_box)
        self.assertEqual(watch.observe(bright, now=100), 'click')
        self.assertEqual(watch.observe(bright, now=101), 'click')
        self.assertEqual(watch.observe(blank, now=102), 'wait')
        self.assertEqual(watch.observe(blank, now=111.9), 'wait')
        self.assertEqual(watch.observe(bright, now=111.99), 'click')
        self.assertIsNone(watch.missing_since)
        self.assertEqual(watch.observe(bright, now=112), 'click')
        self.assertEqual(watch.observe(bright, now=113), 'click')
        # A separate disappearance gets its own full ten-second allowance.
        self.assertEqual(watch.observe(blank, now=120), 'wait')
        self.assertEqual(watch.observe(blank, now=129.99), 'wait')
        self.assertEqual(watch.observe(blank, now=130), 'stop')

    def test_brightness_variations_and_cursor_occlusion(self):
        watch, _ = self.make_watch(2)
        image, _ = dialog(levels=(BRIGHT[0], BRIGHT[1], (20, 185, 66)))
        ImageDraw.Draw(image).rectangle((1180, 545, 1190, 555), fill='white')
        crop = image.crop(watch.capture_box)
        self.assertEqual([watch.observe(crop) for _ in range(3)], ['click'] * 3)

    def test_focus_pause_keeps_selection_and_clicks_on_first_fresh_available_frame(self):
        watch, _ = self.make_watch(2)
        bright, _ = dialog(levels=BRIGHT)
        crop = bright.crop(watch.capture_box)
        self.assertEqual(watch.observe(crop, now=100), 'click')
        self.assertEqual(watch.observe(crop, now=101), 'click')
        watch.pause()
        self.assertTrue(watch.paused)
        self.assertEqual(watch.team, 2)
        self.assertEqual(watch.hwnd, 1)
        self.assertEqual([watch.observe(crop, now=now) for now in (1000, 1001, 1002)],
                         ['click'] * 3)
        self.assertFalse(watch.paused)

    def test_focus_pause_resets_missing_card_timeout(self):
        watch, image = self.make_watch(2)
        blank = Image.new('RGB', image.crop(watch.capture_box).size, 'black')
        self.assertEqual(watch.observe(blank, now=100), 'wait')
        self.assertEqual(watch.observe(blank, now=109), 'wait')
        watch.pause()
        self.assertIsNone(watch.missing_since)
        self.assertEqual(watch.remaining, 10)
        self.assertEqual(watch.observe(blank, now=1000), 'wait')
        self.assertEqual(watch.observe(blank, now=1009.99), 'wait')
        self.assertEqual(watch.observe(blank, now=1010), 'stop')


if __name__ == '__main__':
    unittest.main()
