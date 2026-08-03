"""

Available Commands:

.sux

.fuk

.kiss"""

from telethon import events

from userbot.helpers import edit_animation





@borg.on(events.NewMessage(pattern=r"\.(.*)", outgoing=True))

async def _(event):

    if event.fwd_from:

        return



    input_str = event.pattern_match.group(1)

    if input_str == "fuk":

        await event.edit(input_str)

        animation_chars = [

            "👉       ✊️",

            "👉     ✊️",

            "👉  ✊️",

            "👉✊️💦"

        ]

        await edit_animation(event, animation_chars, interval=0.1, ttl=101)


@borg.on(events.NewMessage(pattern=r"\.(.*)", outgoing=True))

async def _(event):

    if event.fwd_from:

        return



    input_str = event.pattern_match.group(1)

    if input_str == "sux":

        await event.edit(input_str)

        animation_chars = [

            "🤵       👰",

            "🤵     👰",

            "🤵  👰",

            "🤵👼👰"

        ]

        await edit_animation(event, animation_chars, interval=0.2, ttl=101)


""


from telethon import events






@borg.on(events.NewMessage(pattern=r"\.(.*)", outgoing=True))

async def _(event):

    if event.fwd_from:

        return



    input_str = event.pattern_match.group(1)

    if input_str == "kiss":

        await event.edit(input_str)

        animation_chars = [

            "🤵       👰",

            "🤵     👰",

            "🤵  👰",

            "🤵💋👰"

        ]

        await edit_animation(event, animation_chars, interval=0.2, ttl=101)
