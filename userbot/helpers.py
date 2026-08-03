"""Helpers shared by more than one plugin.

Plugins are loaded dynamically, so anything reused by several of them lives
here instead of being copy pasted around ``userbot/plugins``.
"""

import asyncio
import io
import logging
import math
import os
import sys
import traceback

import requests
from PIL import Image
from telethon import utils as tl_utils
from telethon.tl.types import (ChatBannedRights, MessageMediaDocument,
                               MessageMediaPhoto, InputDocument, InputPhoto)

from userbot.uniborgConfig import Config

LOGS = logging.getLogger(__name__)


# =================== ANIMATIONS ===================

async def edit_animation(event, frames, interval=0.5, ttl=None):
    """Play `frames` in place by editing the message of `event`.

    `interval` is the delay in seconds between two frames and `ttl` the number
    of frames to display (the frames are cycled), defaulting to one full cycle.
    """
    for i in range(len(frames) if ttl is None else ttl):
        await asyncio.sleep(interval)
        await event.edit(frames[i % len(frames)])


# =================== TRANSFERS ===================

def _log_progress(action, current, total):
    LOGS.info("%s %s of %s\nCompleted %s", action, current, total,
              (current / total) * 100 if total else 0)


def download_progress(current, total):
    """progress_callback logging the state of a download."""
    _log_progress("Downloaded", current, total)


def upload_progress(current, total):
    """progress_callback logging the state of an upload."""
    _log_progress("Uploaded", current, total)


def ensure_tmp_dir(directory=None):
    """Create the temporary download directory if needed and return it."""
    directory = directory or Config.TMP_DOWNLOAD_DIRECTORY
    if not os.path.isdir(directory):
        os.makedirs(directory)
    return directory


async def text_from_event(event, default=None):
    """Text given to `event`, or the text of the message / file it replies to."""
    input_str = event.pattern_match.group(1)
    if input_str:
        return input_str
    if not event.reply_to_msg_id:
        return default
    replied_message = await event.get_reply_message()
    if not replied_message.media:
        return replied_message.message
    downloaded_file_name = await event.client.download_media(
        replied_message,
        ensure_tmp_dir(),
        progress_callback=download_progress
    )
    with open(downloaded_file_name, "rb") as fd:
        lines = fd.readlines()
    os.remove(downloaded_file_name)
    return "".join(line.decode("UTF-8") + "\r\n" for line in lines)


def paste_to_hastebin(base_url, message, documents_url=None):
    """Paste `message` to a hastebin like service.

    Returns the url of the paste and, when the pasted content is a link, the
    url it redirects to (`None` otherwise).
    """
    response = requests.post(documents_url or f"{base_url}/documents",
                             data=message.encode("UTF-8")).json()
    url = f"{base_url}/{response['key']}"
    original_url = f"{base_url}/v/{response['key']}" if response["isUrl"] else None
    return url, original_url


def zipdir(path, ziph):
    """Add every file below `path` to the `ziph` zipfile handle, moving them."""
    for root, _, files in os.walk(path):
        for file in files:
            ziph.write(os.path.join(root, file))
            os.remove(os.path.join(root, file))


# =================== IMAGES / STICKERS ===================

def is_message_image(message):
    """Whether `message` carries a photo or an image document."""
    if not message.media:
        return False
    if isinstance(message.media, MessageMediaPhoto):
        return True
    if isinstance(message.media, MessageMediaDocument):
        return message.media.document.mime_type.split("/")[0] == "image"
    return False


def resize_image(image, save_location):
    """Scale `image` to fit in a 512x512 sticker and save it as PNG.

    Copyright Rhyse Simpson:
    https://github.com/skittles9823/SkittBot/blob/master/tg_bot/modules/stickers.py
    """
    im = Image.open(image)
    maxsize = (512, 512)
    if (im.width and im.height) < 512:
        size1 = im.width
        size2 = im.height
        if im.width > im.height:
            scale = 512 / size1
            size1new = 512
            size2new = size2 * scale
        else:
            scale = 512 / size2
            size1new = size1 * scale
            size2new = 512
        size1new = math.floor(size1new)
        size2new = math.floor(size2new)
        sizenew = (size1new, size2new)
        im = im.resize(sizenew)
    else:
        im.thumbnail(maxsize)
    im.save(save_location, "PNG")


async def silently_send_message(conv, text):
    """Send `text` in `conv` and consume the answer without leaving it unread."""
    await conv.send_message(text)
    response = await conv.get_response()
    await conv.mark_read(message=response)
    return response


# =================== SNIPS / FILTERS ===================

TYPE_TEXT = 0
TYPE_PHOTO = 1
TYPE_DOCUMENT = 2


def snip_media(snip):
    """Rebuild the media of a stored snip / filter, `None` for a text one."""
    if snip.snip_type == TYPE_PHOTO:
        return InputPhoto(
            int(snip.media_id),
            int(snip.media_access_hash),
            snip.media_file_reference
        )
    if snip.snip_type == TYPE_DOCUMENT:
        return InputDocument(
            int(snip.media_id),
            int(snip.media_access_hash),
            snip.media_file_reference
        )
    return None


def snip_from_message(message):
    """Describe `message` as a snip, as stored by the snip and filter plugins.

    Returns a dict with a `type` and `text`, plus the `id`, `hash` and `fr`
    (file reference) of the media when the message has one.
    """
    snip = {'type': TYPE_TEXT, 'text': message.message or ''}
    if message.media:
        media = None
        if isinstance(message.media, MessageMediaPhoto):
            media = tl_utils.get_input_photo(message.media.photo)
            snip['type'] = TYPE_PHOTO
        elif isinstance(message.media, MessageMediaDocument):
            media = tl_utils.get_input_document(message.media.document)
            snip['type'] = TYPE_DOCUMENT
        if media:
            snip['id'] = media.id
            snip['hash'] = media.access_hash
            snip['fr'] = media.file_reference
    return snip


# =================== PYTHON EXECUTION ===================

async def aexec(code, event):
    """Run `code` as the body of an async function receiving `event`."""
    exec(
        'async def __aexec(event): ' +
        ''.join(f'\n {l}' for l in code.split('\n'))
    )
    return await locals()['__aexec'](event)


async def eval_python(code, event):
    """Run `code` with `aexec` and return whatever it printed or raised."""
    old_stderr = sys.stderr
    old_stdout = sys.stdout
    redirected_output = sys.stdout = io.StringIO()
    redirected_error = sys.stderr = io.StringIO()
    exc = None

    try:
        await aexec(code, event)
    except Exception:
        exc = traceback.format_exc()
    finally:
        stdout = redirected_output.getvalue()
        stderr = redirected_error.getvalue()
        sys.stdout = old_stdout
        sys.stderr = old_stderr

    return exc or stderr or stdout or "Success"


async def edit_or_send_as_document(event, text, file_name, caption=None,
                                   reply_to=None, max_length=None):
    """Edit `event` with `text`, or upload it as a document if it is too long."""
    if len(text) <= (max_length or Config.MAX_MESSAGE_SIZE_LIMIT):
        return await event.edit(text)
    with io.BytesIO(str.encode(text)) as out_file:
        out_file.name = file_name
        await event.client.send_file(
            event.chat_id,
            out_file,
            force_document=True,
            allow_cache=False,
            caption=caption,
            reply_to=reply_to or event.message.id
        )
        await event.delete()


# =================== CHAT RIGHTS ===================

BANNED_RIGHTS = ChatBannedRights(
    until_date=None,
    view_messages=True,
    send_messages=True,
    send_media=True,
    send_stickers=True,
    send_gifs=True,
    send_games=True,
    send_inline=True,
    embed_links=True,
)

UNBAN_RIGHTS = ChatBannedRights(
    until_date=None,
    send_messages=None,
    send_media=None,
    send_stickers=None,
    send_gifs=None,
    send_games=None,
    send_inline=None,
    embed_links=None,
)

MUTE_RIGHTS = ChatBannedRights(until_date=None, send_messages=True)

UNMUTE_RIGHTS = ChatBannedRights(until_date=None, send_messages=False)
