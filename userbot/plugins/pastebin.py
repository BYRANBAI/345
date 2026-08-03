"""IX.IO pastebin like site
Syntax: .paste"""
from telethon import events
from datetime import datetime
from userbot.utils import admin_cmd
from userbot.helpers import paste_to_hastebin, text_from_event


@borg.on(admin_cmd("paste ?(.*)"))
async def _(event):
    if event.fwd_from:
        return
    start = datetime.now()
    message = await text_from_event(
        event, "SYNTAX: `.paste <long text to include>`")
    url, original_url = paste_to_hastebin("https://del.dog", message)
    end = datetime.now()
    ms = (end - start).seconds
    if original_url:
        await event.edit("Dogged to {} in {} seconds. GoTo Original URL: {}".format(url, ms, original_url))
    else:
        await event.edit("Dogged to {} in {} seconds".format(url, ms))
