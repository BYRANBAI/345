"""Evaluate Python Code inside Telegram
Syntax: .eval PythonCode"""
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this
# file, You can obtain one at http://mozilla.org/MPL/2.0/.

from telethon import events, errors, functions, types
import inspect
import asyncio
from uniborg.util import admin_cmd
from userbot.helpers import edit_or_send_as_document, eval_python


@borg.on(admin_cmd("eval", allow_sudo=True))
@borg.on(admin_cmd("eval"))
async def _(event):
    if event.fwd_from:
        return
    await event.edit("Processing ...")
    cmd = event.text.split(" ", maxsplit=1)[1]
    reply_to_id = event.message.id
    if event.reply_to_msg_id:
        reply_to_id = event.reply_to_msg_id

    evaluation = await eval_python(cmd, event)
    final_output = "**EVAL**: `{}` \n\n **OUTPUT**: \n`{}` \n".format(cmd, evaluation)

    await edit_or_send_as_document(event, final_output, "eval.text",
                                   caption=cmd, reply_to=reply_to_id)
