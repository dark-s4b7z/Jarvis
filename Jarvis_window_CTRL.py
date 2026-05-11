import os
import subprocess
import logging
import sys
import asyncio
from fuzzywuzzy import process

try:
    import win32gui
    import win32con
except ImportError:
    win32gui = None
    win32con = None

try:
    import pygetwindow as gw
except ImportError:
    gw = None

from langchain.tools import tool

# UTF-8 encoding and logger setup
sys.stdout.reconfigure(encoding="utf-8")
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Application command mappings
APP_MAPPINGS = {
    "notepad": "notepad",
    "calculator": "calc",
    "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "vlc": r"C:\Program Files\VideoLAN\VLC\vlc.exe",
    "command prompt": "cmd",
    "control panel": "control",
    "settings": "start ms-settings:",
    "paint": "mspaint",
    "vs code": r"C:\Users\gaura\AppData\Local\Programs\Microsoft VS Code\Code.exe",
    "postman": r"C:\Users\gaura\AppData\Local\Postman\Postman.exe",
    "jio sphere browser": r"C:\Users\Gaurav\AppData\Local\JIO\JioSphere\Application\JioSphere.exe",
}


# -------------------------
# Window Focus Utility
# -------------------------
async def focus_window(title_keyword: str) -> bool:
    if not gw:
        logger.warning("⚠ pygetwindow ইনস্টল করা নেই।")
        return False

    await asyncio.sleep(1.5)
    title_keyword = title_keyword.lower().strip()

    for window in gw.getAllWindows():
        try:
            if title_keyword in window.title.lower():
                if window.isMinimized:
                    window.restore()
                window.activate()
                logger.info(f"🪟 উইন্ডো ফোকাস করা হয়েছে: {window.title}")
                return True
        except Exception:
            continue

    return False


# -------------------------
# File and Folder Indexing
# -------------------------
async def index_items(base_dirs):
    item_index = []

    for base_dir in base_dirs:
        for root, dirs, files in os.walk(base_dir):
            for d in dirs:
                item_index.append(
                    {
                        "name": d,
                        "path": os.path.join(root, d),
                        "type": "folder",
                    }
                )
            for f in files:
                item_index.append(
                    {
                        "name": f,
                        "path": os.path.join(root, f),
                        "type": "file",
                    }
                )

    logger.info(f"✅ মোট {len(item_index)} টি ফাইল ও ফোল্ডার ইনডেক্স করা হয়েছে।")
    return item_index


async def search_item(query, index, item_type):
    filtered = [item for item in index if item["type"] == item_type]
    choices = [item["name"] for item in filtered]

    if not choices:
        return None

    result = process.extractOne(query, choices)
    if not result:
        return None

    best_match, score = result
    logger.info(f"🔍 '{query}' এর সাথে '{best_match}' মিলেছে (স্কোর: {score})")

    if score > 70:
        for item in filtered:
            if item["name"] == best_match:
                return item

    return None


# -------------------------
# File and Folder Actions
# -------------------------
async def open_folder(path):
    try:
        if os.name == "nt":
            os.startfile(path)
        else:
            subprocess.call(["xdg-open", path])

        await focus_window(os.path.basename(path))
    except Exception as e:
        logger.error(f"❌ ফোল্ডার খুলতে সমস্যা হয়েছে: {e}")


async def play_file(path):
    try:
        if os.name == "nt":
            os.startfile(path)
        else:
            subprocess.call(["xdg-open", path])

        await focus_window(os.path.basename(path))
    except Exception as e:
        logger.error(f"❌ ফাইল খুলতে সমস্যা হয়েছে: {e}")


async def create_folder(path):
    try:
        os.makedirs(path, exist_ok=True)
        return f"✅ ফোল্ডার তৈরি করা হয়েছে: {path}"
    except Exception as e:
        return f"❌ ফোল্ডার তৈরি করতে সমস্যা হয়েছে: {e}"


async def rename_item(old_path, new_path):
    try:
        os.rename(old_path, new_path)
        return f"✅ নাম পরিবর্তন করা হয়েছে: {os.path.basename(new_path)}"
    except Exception as e:
        return f"❌ নাম পরিবর্তন করতে সমস্যা হয়েছে: {e}"


async def delete_item(path):
    try:
        if os.path.isdir(path):
            os.rmdir(path)
        else:
            os.remove(path)

        return f"🗑️ সফলভাবে মুছে ফেলা হয়েছে: {path}"
    except Exception as e:
        return f"❌ মুছতে সমস্যা হয়েছে: {e}"


# -------------------------
# Application Control Tools
# -------------------------
@tool
async def open_app(app_title: str) -> str:
    """
    ডেস্কটপ অ্যাপ যেমন Notepad, Chrome, VLC ইত্যাদি খুলে দেয়।
    """

    app_title = app_title.lower().strip()
    app_command = APP_MAPPINGS.get(app_title, app_title)

    try:
        await asyncio.create_subprocess_shell(
            f'start "" "{app_command}"',
            shell=True,
        )

        focused = await focus_window(app_title)

        if focused:
            return f"🚀 {app_title} চালু করা হয়েছে এবং ফোকাসে আনা হয়েছে।"

        return f"🚀 {app_title} চালু করা হয়েছে।"

    except Exception as e:
        return f"❌ {app_title} চালু করতে সমস্যা হয়েছে: {e}"


@tool
async def close_app(window_title: str) -> str:
    """
    নির্দিষ্ট অ্যাপ বা উইন্ডো বন্ধ করে।
    """

    if not win32gui:
        return "❌ win32gui ইনস্টল করা নেই।"

    closed = False

    def enum_handler(hwnd, _):
        nonlocal closed

        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)

            if window_title.lower() in title.lower():
                win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
                closed = True

    win32gui.EnumWindows(enum_handler, None)

    if closed:
        return f"✅ {window_title} বন্ধ করা হয়েছে।"

    return f"❌ {window_title} নামে কোনো উইন্ডো পাওয়া যায়নি।"


# -------------------------
# File and Folder Management Tool
# -------------------------
@tool
async def folder_file(command: str) -> str:
    """
    ফাইল ও ফোল্ডার খোলা, তৈরি, নাম পরিবর্তন বা মুছে ফেলার কাজ করে।
    """

    folders_to_index = ["D:/"]
    index = await index_items(folders_to_index)
    command_lower = command.lower().strip()

    # Create folder
    if "create folder" in command_lower:
        folder_name = command_lower.replace("create folder", "").strip()
        path = os.path.join("D:/", folder_name)
        return await create_folder(path)

    # Rename
    if "rename" in command_lower:
        parts = command_lower.replace("rename", "").strip().split("to")

        if len(parts) == 2:
            old_name = parts[0].strip()
            new_name = parts[1].strip()

            item = await search_item(old_name, index, "folder")
            if not item:
                item = await search_item(old_name, index, "file")

            if item:
                new_path = os.path.join(
                    os.path.dirname(item["path"]),
                    new_name,
                )
                return await rename_item(item["path"], new_path)

        return "❌ সঠিকভাবে rename command দেওয়া হয়নি।"

    # Delete
    if "delete" in command_lower:
        search_query = command_lower.replace("delete", "").strip()

        item = await search_item(search_query, index, "folder")
        if not item:
            item = await search_item(search_query, index, "file")

        if item:
            return await delete_item(item["path"])

        return "❌ মুছে ফেলার জন্য কোনো ফাইল বা ফোল্ডার পাওয়া যায়নি।"

    # Open folder
    if "folder" in command_lower or "open folder" in command_lower:
        search_query = (
            command_lower
            .replace("open folder", "")
            .replace("folder", "")
            .strip()
        )

        item = await search_item(search_query, index, "folder")

        if item:
            await open_folder(item["path"])
            return f"✅ ফোল্ডার খোলা হয়েছে: {item['name']}"

        return "❌ কোনো ফোল্ডার পাওয়া যায়নি।"

    # Open file
    item = await search_item(command, index, "file")

    if item:
        await play_file(item["path"])
        return f"✅ ফাইল খোলা হয়েছে: {item['name']}"

    return "⚠ কোনো মিল পাওয়া যায়নি।"