"""Regression tests against actual faction cards supplied by the user."""
import unittest

from PIL import Image

from wd_autojoin.card_detection import CardWatch, detect_cards

from tests.helpers import CARD_CENTERS, EMBLEM_BOXES, STATES, load_capture


class RealScreenshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.images = {name: load_capture(name) for name in STATES}
        cls.layouts = {name: detect_cards(image, CARD_CENTERS[0])
                       for name, image in cls.images.items()}

    def test_available_teams_click_and_unavailable_teams_wait_at_multiple_scales(self):
        for name, expected in STATES.items():
            for scale in (.5, .75, 1, 1.5):
                image = load_capture(name, scale)
                for team, available in enumerate(expected):
                    with self.subTest(capture=name, scale=scale, team=team):
                        position = tuple(round(value * scale) for value in CARD_CENTERS[team])
                        layout = detect_cards(image, position)
                        self.assertEqual(layout.team_at(*position), team)
                        watch = CardWatch(1, team, layout, image)
                        self.assertEqual(watch.ready, available)
                        self.assertEqual(watch.observe(image.crop(watch.capture_box), now=100),
                                         'click' if available else 'wait')
                        self.assertIsNone(watch.missing_since)
                        # The automatic click must land on the actual emblem, not its hover fill.
                        left, top, right, bottom = EMBLEM_BOXES[team]
                        x, y = watch.click_position
                        self.assertTrue(left * scale <= x < right * scale)
                        self.assertTrue(top * scale <= y < bottom * scale)

    def test_every_pair_of_captures_changes_only_the_selected_teams_click_decision(self):
        for initial, initial_states in STATES.items():
            for following, following_states in STATES.items():
                for team in range(3):
                    with self.subTest(initial=initial, following=following, team=team):
                        watch = CardWatch(1, team, self.layouts[initial], self.images[initial])
                        crop = self.images[following].crop(watch.capture_box)
                        # Reusing the original capture box also checks that hover changes
                        # do not look like missing cards or require recalibration.
                        if not following_states[team]:
                            expected = ['wait'] * 4
                        elif initial_states[team]:
                            expected = ['click']
                        else:
                            expected = ['wait', 'wait', 'click']
                        actual = [watch.observe(crop, now=100 + index * .06)
                                  for index in range(len(expected))]
                        self.assertEqual(actual, expected)
                        self.assertIsNone(watch.missing_since)

    def test_full_window_detection_then_cropped_observation_preserves_availability(self):
        # Restore the original window dimensions to exercise initial detection's
        # downsampling, followed by the unscaled per-tick card crop.
        for name, expected in STATES.items():
            image = Image.new('RGB', (2560, 1440), '#181818')
            image.paste(self.images[name], (960, 540))
            layout = detect_cards(image, (1480, 740))
            for team, available in enumerate(expected):
                with self.subTest(capture=name, team=team):
                    watch = CardWatch(1, team, layout, image)
                    self.assertEqual(watch.ready, available)
                    self.assertEqual(watch.observe(image.crop(watch.capture_box), now=100),
                                     'click' if available else 'wait')
                    self.assertIsNone(watch.missing_since)

    def test_green_flash_does_not_click_until_three_fresh_available_frames(self):
        watch = CardWatch(1, 2, self.layouts['b1r0g0'], self.images['b1r0g0'])
        dim = self.images['b1r0g0'].crop(watch.capture_box)
        bright = self.images['b1r0g1'].crop(watch.capture_box)
        frames = [dim, bright, bright, dim, bright, bright, bright]
        self.assertEqual([watch.observe(frame, now=100 + index * .06)
                          for index, frame in enumerate(frames)],
                         ['wait', 'wait', 'wait', 'wait', 'wait', 'wait', 'click'])

    def test_green_becoming_unavailable_during_retry_never_clicks_again(self):
        watch = CardWatch(1, 2, self.layouts['b1r0g1'], self.images['b1r0g1'])
        bright = self.images['b1r0g1'].crop(watch.capture_box)
        dim = self.images['b1r0g0'].crop(watch.capture_box)
        self.assertEqual(watch.observe(bright, now=100), 'click')
        watch.clicked(now=100)
        for now in (100.1, 100.9, 101.1, 102, 110):
            self.assertEqual(watch.observe(dim, now=now), 'wait')
            self.assertIsNone(watch.missing_since)
        self.assertEqual([watch.observe(bright, now=now) for now in (111, 111.06, 111.12)],
                         ['wait', 'wait', 'click'])


if __name__ == '__main__':
    unittest.main()
