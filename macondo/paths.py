"""Where the working files lie: the game's own data, the bare land, the resource pack while it is made. MACONDO_WORK overrides the place."""
import os

WORK = os.environ.get('MACONDO_WORK', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work'))
ASSETS, WORLD, PACK = (os.path.join(WORK, d) for d in ('assets', 'world', 'pack'))


def font(name, size):
    """A typeface of Windows. The ones of show bills and signs (Rockwell, Bodoni, Bernard, Playbill ...) come with Microsoft Office; where they are missing Times Bold stands in."""
    from PIL import ImageFont
    p = 'C:/Windows/Fonts/' + name; return ImageFont.truetype(p if os.path.exists(p) else 'C:/Windows/Fonts/timesbd.ttf', size)
