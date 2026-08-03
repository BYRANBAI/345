"""Emoji

Available Commands:

.ok"""

from telethon import events


from userbot.utils import admin_cmd
from userbot.helpers import edit_animation

@borg.on(admin_cmd("(.*)"))
async def _(event):
    if event.fwd_from:
        return
    input_str = event.pattern_match.group(1)
    if input_str == "ok":
        await event.edit(input_str)
        animation_chars = [
            "F",
            "U",
            "C",
            "K",
            "Y",
            "O",
            "U",
            "B",
            "C",
            "FK",
            "UU",
            "FCUK",
            "UOY",
            "C",
            "F",
            "Y",
            "F",
            "Ok Sar 😇"
        ]

        await edit_animation(event, animation_chars, interval=0.00001, ttl=90)
