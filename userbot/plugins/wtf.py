"""Emoji

Available Commands:

.wtf"""

from telethon import events


from userbot.utils import admin_cmd
from userbot.helpers import edit_animation

@borg.on(admin_cmd("(.*)"))
async def _(event):
    if event.fwd_from:
        return
    input_str = event.pattern_match.group(1)
    if input_str == "wtf":
        await event.edit(input_str)
        animation_chars = [
            "What",
            "What The",
            "What The F",
            "What The F Brah",
            "What The F Brah\nhttps://telegra.ph//file/f3b760e4a99340d331f9b.jpg"
        ]

        await edit_animation(event, animation_chars, interval=0.3, ttl=5)
