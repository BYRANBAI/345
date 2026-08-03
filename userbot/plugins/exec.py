from telethon import events, errors, functions, types
import inspect
import asyncio
from userbot.helpers import edit_or_send_as_document, eval_python


@command(pattern="^.exec")
async def _(event):
    if event.fwd_from:
        return
    await event.edit("Processing ...")
    cmd = event.text.split(" ", maxsplit=1)[1]
    reply_to_id = event.message.id
    if event.reply_to_msg_id:
        reply_to_id = event.reply_to_msg_id

    evaluation = await eval_python(cmd, event)
    final_output = "**EXEC**: `{}` \n\n **OUTPUT**: \n`{}` \n".format(cmd, evaluation)

    await edit_or_send_as_document(event, final_output, "eval.text",
                                   caption=f"**PROCCESSED**: `{cmd}`",
                                   reply_to=reply_to_id, max_length=4096)
