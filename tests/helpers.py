"""Shared synthetic dialogs and real screenshot fixtures."""
from pathlib import Path

from PIL import Image, ImageDraw


DIM = ((21, 52, 74), (71, 23, 17), (11, 53, 27))


def dialog(scale=1, origin=(791, 504), levels=None, hover=None):
    """Synthetic dialog matching the supplied screenshot's proportions.

    Emblems have holes and disconnected pieces; counters and hover fills
    must not be mistaken for an emblem. This is not a real game capture.
    """
    image = Image.new('RGB', (round(2048 * scale), round(1152 * scale)), '#181818')
    draw = ImageDraw.Draw(image)
    boxes = []
    for team in range(3):
        l = round((origin[0] + team * 160) * scale)
        t = round(origin[1] * scale)
        r, b = l + round(145 * scale), t + round(190 * scale)
        draw.rectangle((l, t, r, b), fill=('#592f2b' if team == hover else 'black'),
                       outline='#555555')
        x, y = l + round(32 * scale), t + round(25 * scale)
        size = round(82 * scale)
        color = (levels or DIM)[team]
        if team == 0:
            draw.rectangle((x, y, x + size, y + size), fill=color)
            draw.rectangle((x + size // 3, y + size // 3,
                            x + 2 * size // 3, y + 2 * size // 3), fill='black')
            draw.line((x + size // 2, y, x + size // 2, y + size), fill='black', width=2)
        elif team == 1:
            draw.polygon(((x, y), (x + size, y), (x + size // 2, y + size)), fill=color)
            draw.polygon(((x + size // 4, y), (x + size // 2, y + size // 2),
                          (x + 3 * size // 4, y)), fill='black')
        else:
            draw.ellipse((x, y, x + size, y + size), fill=color)
            draw.ellipse((x + size // 3, y + size // 3,
                          x + 2 * size // 3, y + 2 * size // 3), fill='black')
        # Digits are colored too, but are much smaller than the emblem.
        draw.text((l + round(62 * scale), t + round(156 * scale)), '32', fill=color)
        boxes.append((l, t, r, b))
    return image, boxes


FIXTURES = Path(__file__).parent / 'fixtures' / 'faction_cards'
STATES = {
    'b0r1g0': (False, True, False),
    'b1r0g0': (True, False, False),
    'b1r0g1': (True, False, True),
    'b1r1g1': (True, True, True),
}
# Annotated independently of the detector, in the cropped screenshots.
CARD_CENTERS = ((120, 200), (320, 200), (520, 200))
EMBLEM_BOXES = ((68, 120, 174, 226), (260, 120, 380, 226), (468, 120, 574, 226))


def load_capture(name, scale=1):
    with Image.open(FIXTURES / f'{name}.png') as source:
        image = source.convert('RGB')
    if scale != 1:
        image = image.resize((round(image.width * scale), round(image.height * scale)),
                             Image.Resampling.LANCZOS)
    return image


def filter_capture(image, gain=1, offset=0, gamma=1):
    """Simulate a display filter's tonal changes, including channel clipping."""
    lut = [max(0, min(255, round(gain * 255 * (value / 255) ** gamma + offset)))
           for value in range(256)]
    return image.point(lut * 3)
