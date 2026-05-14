import io
import random

from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

from users.constants import (
    AVATAR_COLORS,
    AVATAR_SIZE,
    AVATAR_FONT_NAME,
    AVATAR_FONT_SIZE,
    AVATAR_TEXT_COLOR,
    AVATAR_ANCHOR,
)


def generate_avatar(letter):
    color = random.choice(AVATAR_COLORS)
    img = Image.new('RGB', (AVATAR_SIZE, AVATAR_SIZE), color=color)
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(AVATAR_FONT_NAME, AVATAR_FONT_SIZE)
    except Exception:
        font = ImageFont.load_default()
    text = letter.upper()
    bbox = draw.textbbox(AVATAR_ANCHOR, text, font=font)
    x = (AVATAR_SIZE - (bbox[2] - bbox[0])) / 2 - bbox[0]
    y = (AVATAR_SIZE - (bbox[3] - bbox[1])) / 2 - bbox[1]
    draw.text((x, y), text, fill=AVATAR_TEXT_COLOR, font=font)
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    return ContentFile(buffer.getvalue())
