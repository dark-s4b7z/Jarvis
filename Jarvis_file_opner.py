import os
import subprocess
import sys
import logging
from fuzzywuzzy import process
import asyncio

try:
    import pygetwindow as gw
except ImportError:
    gw = None

from langchain.tools import tool

sys.stdout.reconfigure(encoding="utf-8")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def focus_window(title_keyword: str) -> bool:
    if not gw:
        logger.warning("⚠ pygetwindow ইনস্টল করা নেই।")
        return False

    await asyncio.sleep(1.5)
    title_keyword = title_keyword.lower().strip()

    for window in gw.getAllWindows():
        if title_keyword in window.title.lower():
            if window.isMinimized:
                window.restore()
            window.activate()
            logger.info(f"🪟 উইন্ডো ফোকাস করা হয়েছে: {window.title}")
            return True

    logger.warning("⚠ ফোকাস করার জন্য কোনো উইন্ডো পাওয়া যায়নি।")
    return False


async def index_files(base_dirs):
    file_index = []

    for base_dir in base_dirs:
        for root, _, files in os.walk(base_dir):
            for f in files:
                file_index.append(
                    {
                        "name": f,
                        "path": os.path.join(root, f),
                        "type": "file",
                    }
                )

    logger.info(f"✅ {base_dirs} থেকে মোট {len(file_index)} টি ফাইল ইনডেক্স করা হয়েছে।")
    return file_index


async def search_file(query, index):
    choices = [item["name"] for item in index]

    if not choices:
        logger.warning("⚠ মিল খুঁজে দেখার জন্য কোনো ফাইল নেই।")
        return None

    result = process.extractOne(query, choices)

    if not result:
        return None

    best_match, score = result
    logger.info(f"🔍 '{query}' এর সাথে '{best_match}' মিলে গেছে (স্কোর: {score})")

    if score > 70:
        for item in index:
            if item["name"] == best_match:
                return item

    return None


async def open_file(item):
    try:
        logger.info(f"📂 ফাইল খোলা হচ্ছে: {item['path']}")

        if os.name == "nt":
            os.startfile(item["path"])
        else:
            subprocess.call(
                ["open" if sys.platform == "darwin" else "xdg-open", item["path"]]
            )

        # ফাইল খোলার পর সংশ্লিষ্ট উইন্ডোতে ফোকাস
        await focus_window(item["name"])

        return f"✅ ফাইল সফলভাবে খোলা হয়েছে: {item['name']}"

    except Exception as e:
        logger.error(f"❌ ফাইল খুলতে সমস্যা হয়েছে: {e}")
        return f"❌ ফাইল খুলতে ব্যর্থ হয়েছি। ত্রুটি: {e}"


async def handle_command(command, index):
    item = await search_file(command, index)

    if item:
        return await open_file(item)

    logger.warning("❌ কোনো ফাইল পাওয়া যায়নি।")
    return "❌ কোনো ফাইল পাওয়া যায়নি।"


@tool
async def Play_file(name: str) -> str:
    """
    D ড্রাইভ থেকে নির্দিষ্ট নামের ফাইল খুঁজে বের করে সেটি খুলে দেয়।

    এই tool ব্যবহার করো যখন ব্যবহারকারী কোনো ভিডিও, PDF, ডকুমেন্ট,
    ছবি বা অন্য কোনো ফাইল খুলতে বলে।

    উদাহরণ:
    - "D ড্রাইভ থেকে আমার রেজিউমে খুলে দাও"
    - "project report open করো"
    - "MP4 ফাইল চালাও"
    """

    folders_to_index = ["D:/"]
    index = await index_files(folders_to_index)
    command = name.strip()

    return await handle_command(command, index)