"""Detect the three faction emblems; never depend on the clicked pixel's color."""
from dataclasses import dataclass
from itertools import product
from statistics import median
from time import monotonic

from .build_config import (
    AVAILABLE_FRAMES,
    AVAILABLE_LEVELS,
    DISAPPEAR_TIMEOUT_SECONDS,
    RETRY_DELAY_MS,
)
from .localization import tr


def color_team(rgb):
    r, g, b = rgb
    # Channel differences survive a brightness offset. Ratios of raw channels
    # do not: a raised black level used to make bright emblems disappear.
    chroma = max(rgb) - min(rgb)
    if chroma < 8:
        return None
    # Allow the top two channels to clip together under increased contrast.
    if b >= g > r and g - r >= chroma * .3:
        return 0
    if r > max(g, b) and abs(g - b) <= chroma * .35:
        return 1
    if g > b >= r and b - r <= chroma * .6:
        return 2
    return None


def groups(values, gap):
    result = []
    for value in values:
        if not result or value - result[-1][-1] > gap:
            result.append([])
        result[-1].append(value)
    return result


@dataclass(frozen=True)
class CardLayout:
    cards: tuple
    emblems: tuple

    def team_at(self, x, y):
        for team, (left, top, right, bottom) in enumerate(self.cards):
            if left <= x < right and top <= y < bottom:
                return team
        return None


def detect_cards(image, position):
    """Find a blue/red/green emblem row and the card containing position.

    Geometry follows the faction dialog, scaled from emblem spacing rather
    than hard-coded screen coordinates. Reject other screens and card gaps.
    """
    scale = min(1, 960 / image.width, 720 / image.height)
    small = image.convert('RGB')
    if scale < 1:
        small = small.resize((round(image.width * scale), round(image.height * scale)))
    sx, sy = small.width / image.width, small.height / image.height
    # A hover fill has the emblem's hue. Search several color-strength bands
    # so both a dim emblem and a bright emblem over a hover fill can be found.
    thresholds = (8, 24, 48, 80, 120)
    rows = [[[[] for _ in range(small.height)] for _ in thresholds] for _ in range(3)]
    pixels = small.load()
    for y in range(small.height):
        for x in range(small.width):
            team = color_team(pixels[x, y])
            if team is not None:
                chroma = max(pixels[x, y]) - min(pixels[x, y])
                for threshold, team_rows in zip(thresholds, rows[team]):
                    if chroma < threshold:
                        break
                    team_rows[y].append(x)
    candidates = []
    for team_bands in rows:
        boxes = {}
        for team_rows in team_bands:
            for count, box in emblem_candidates(team_rows):
                boxes[box] = max(count, boxes.get(box, 0))
        candidates.append(sorted(boxes, key=boxes.get, reverse=True)[:8])
    layouts = []
    for emblems in product(*candidates):
        centers = [((box[0] + box[2]) / 2, (box[1] + box[3]) / 2) for box in emblems]
        heights = [box[3] - box[1] for box in emblems]
        height = median(heights)
        gaps = [centers[i + 1][0] - centers[i][0] for i in range(2)]
        step = sum(gaps) / 2
        if (min(gaps) <= 0 or abs(gaps[0] - gaps[1]) > step * .15
                or not 1.4 * height < step < 2.8 * height
                or max(heights) > min(heights) * 1.5
                or max(y for _, y in centers) - min(y for _, y in centers) > height * .2):
            continue
        top = median(box[1] for box in emblems) - height * .3
        bottom = top + step * 1.19
        cards = tuple((round((cx - step * .455) / sx), round(top / sy),
                       round((cx + step * .455) / sx), round(bottom / sy))
                      for cx, _ in centers)
        if any(l < 0 or t < 0 or r > image.width or b > image.height for l, t, r, b in cards):
            continue
        layout = CardLayout(cards, tuple((round(l / sx), round(t / sy),
                                          round(r / sx), round(b / sy))
                                         for l, t, r, b in emblems))
        if layout.team_at(*position) is not None:
            layouts.append((height, layout))
    if not layouts:
        raise ValueError(tr("cards_not_found"))
    return max(layouts, key=lambda item: item[0])[1]


def emblem_candidates(team_rows):
    """Find emblem-sized shapes within one hue and color-strength band."""
    for band in groups([y for y, xs in enumerate(team_rows) if len(xs) >= 2], 3):
        top, bottom = band[0], band[-1] + 1
        height = bottom - top
        if height < 10:
            continue  # Player-count digits are not emblems.
        columns = {}
        for y in band:
            for x in team_rows[y]:
                columns[x] = columns.get(x, 0) + 1
        for span in groups(sorted(x for x, count in columns.items() if count >= 2),
                           max(3, height * .35)):
            left, right = span[0], span[-1] + 1
            count = sum(columns[x] for x in span)
            if .45 * height <= right - left <= 1.8 * height and count > height ** 2 * .08:
                yield count, (left, top, right, bottom)


def emblem_signal(image, box, team):
    """Measure emblem color strength independently of the raised black level."""
    crop = image.crop(box).convert('RGB')
    crop.thumbnail((64, 64))
    pixels = crop.load()
    levels = [max(pixels[x, y]) - min(pixels[x, y])
              for y in range(crop.height) for x in range(crop.width)
              if color_team(pixels[x, y]) == team]
    if levels:
        # Hover backgrounds share the emblem's hue, but have weaker color.
        # Use the upper tenth to locate the emblem band without letting a
        # handful of cursor pixels set the cutoff.
        cutoff = sorted(levels)[int((len(levels) - 1) * .9)] * .6
        levels = [level for level in levels if level >= cutoff]
    return (median(levels), len(levels)) if levels else (0, 0)


class CardWatch:
    def __init__(self, hwnd, team, layout, image, click_position):
        self.hwnd, self.team = hwnd, team
        self.window_size = image.size
        self.click_position = click_position  # Game-client coordinates from selection.
        self.capture_box = (layout.cards[0][0], layout.cards[0][1],
                            layout.cards[2][2], layout.cards[2][3])
        left, top, _, _ = self.capture_box
        self.emblems = tuple((l - left, t - top, r - left, b - top)
                             for l, t, r, b in layout.emblems)
        signals = [emblem_signal(image, box, i) for i, box in enumerate(layout.emblems)]
        self.counts = [count for _, count in signals]
        self.initial_available = signals[team][0] >= AVAILABLE_LEVELS[team]
        self.matches = 0
        self.missing_since = None
        self.remaining = DISAPPEAR_TIMEOUT_SECONDS
        self.paused = False
        self.retry_at = 0.0

    @property
    def ready(self):
        return self.initial_available or self.matches >= AVAILABLE_FRAMES

    def pause(self):
        """Keep the selection while discarding frames captured before focus loss."""
        self.paused = True
        self.initial_available = False
        self.matches = 0
        self.missing_since = None
        self.remaining = DISAPPEAR_TIMEOUT_SECONDS
        self.retry_at = 0.0

    def clicked(self, now=None):
        """Keep watching after an attempt; retry only after fresh confirmation."""
        now = monotonic() if now is None else now
        self.initial_available = False
        self.matches = 0
        self.retry_at = now + RETRY_DELAY_MS / 1000

    def observe(self, image, now=None):
        self.paused = False
        now = monotonic() if now is None else now
        signals = [emblem_signal(image, box, i) for i, box in enumerate(self.emblems)]
        if any(count < max(8, expected * .4) or count > expected * 2.2
               for (_, count), expected in zip(signals, self.counts)):
            self.initial_available = False
            self.matches = 0
            self.retry_at = 0.0
            if self.missing_since is None:
                self.missing_since = now
            self.remaining = max(0.0, DISAPPEAR_TIMEOUT_SECONDS - (now - self.missing_since))
            return 'stop' if self.remaining <= 0 else 'wait'
        self.missing_since = None
        self.remaining = DISAPPEAR_TIMEOUT_SECONDS
        # A dim emblem remains recognizable: no exact RGB match or bright
        # calibration is required. Ignore transitional color strength for clicking.
        available = signals[self.team][0] >= AVAILABLE_LEVELS[self.team]
        if not available:
            self.initial_available = False
            # A new opening must not inherit the previous attempt's cooldown.
            self.retry_at = 0.0
        self.matches = self.matches + 1 if available and now >= self.retry_at else 0
        # The default confirms availability in this same frame. Additional
        # consecutive frames can still be configured for slower confirmation.
        return 'click' if self.ready else 'wait'
