
from telethon import events
import subprocess
from telethon.errors import MessageEmptyError, MessageTooLongError, MessageNotModifiedError
import io
import asyncio
import time
from userbot.utils import admin_cmd
import glob
import os
import sys
try:
 import instantmusic , subprocess
except:
 subprocess.check_call([sys.executable, "-m", "pip", "install", "instantmusic"])
 


def remove_mp3_files():
    for mp3_file in glob.glob("*.mp3"):
        os.remove(mp3_file)


remove_mp3_files()


def bruh(name):
    subprocess.call(["instantmusic", "-q", "-s", name])
    

@borg.on(admin_cmd(pattern="song ?(.*)"))
async def _(event):
    if event.fwd_from:
        return
    DELAY_BETWEEN_EDITS = 0.3
    PROCESS_RUN_TIME = 100
    cmd = event.pattern_match.group(1)
    reply_to_id = event.message.id
    if event.reply_to_msg_id:
        reply_to_id = event.reply_to_msg_id
    await event.edit("ok finding the song")    
    bruh(str(cmd))
    l = glob.glob("*.mp3")
    loa = l[0]
    await event.edit("sending song")
    await borg.send_file(
                event.chat_id,
                loa,
                force_document=True,
                allow_cache=False,
                caption=cmd,
                reply_to=reply_to_id
            )
    remove_mp3_files()
