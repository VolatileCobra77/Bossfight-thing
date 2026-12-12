import enum


def number_to_unit_string(num: float) -> str:
    if (num >= 1000000000):
        return f"{num/1000000000:.1f}B"
    elif (num >= 1000000):
        return f"{num/1000000:.1f}M"
    elif (num >= 1000):
        return f"{num/1000:.1f}K"
    else:
        return str(num)

class SpriteRenderLayer(enum.Enum):
    BACKGROUND = 1
    MIDGROUND = 2
    FOREGROUND = 3