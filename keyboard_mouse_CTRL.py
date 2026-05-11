import pyautogui
import asyncio
import time
from datetime import datetime
from pynput.keyboard import Key, Controller as KeyboardController
from pynput.mouse import Button, Controller as MouseController
from typing import List
from langchain.tools import tool
import codecs


# ---------------------
# SafeController Class
# ---------------------
class SafeController:
    def __init__(self):
        self.active = False
        self.activation_time = None
        self.keyboard = KeyboardController()
        self.mouse = MouseController()

        self.valid_keys = set("abcdefghijklmnopqrstuvwxyz1234567890")

        self.special_keys = {
            "enter": Key.enter,
            "space": Key.space,
            "tab": Key.tab,
            "shift": Key.shift,
            "ctrl": Key.ctrl,
            "alt": Key.alt,
            "esc": Key.esc,
            "backspace": Key.backspace,
            "delete": Key.delete,
            "up": Key.up,
            "down": Key.down,
            "left": Key.left,
            "right": Key.right,
            "caps_lock": Key.caps_lock,
            "cmd": Key.cmd,
            "win": Key.cmd,
            "home": Key.home,
            "end": Key.end,
            "page_up": Key.page_up,
            "page_down": Key.page_down,
        }

    def resolve_key(self, key):
        return self.special_keys.get(key.lower(), key)

    def log(self, action: str):
        with open("control_log.txt", "a", encoding="utf-8") as f:
            f.write(f"{datetime.now()}: {action}\n")

    def activate(self, token=None):
        if token != "my_secret_token":
            self.log("অ্যাক্টিভেশন ব্যর্থ হয়েছে।")
            return

        self.active = True
        self.activation_time = time.time()
        self.log("কন্ট্রোলার সাময়িকভাবে সক্রিয় করা হয়েছে।")

    def deactivate(self):
        self.active = False
        self.log("কন্ট্রোলার নিষ্ক্রিয় করা হয়েছে।")

    def is_active(self):
        return self.active

    async def move_cursor(self, direction: str, distance: int = 100):
        if not self.is_active():
            return "🛑 কন্ট্রোলার সক্রিয় নেই।"

        x, y = self.mouse.position

        if direction == "left":
            self.mouse.position = (x - distance, y)
        elif direction == "right":
            self.mouse.position = (x + distance, y)
        elif direction == "up":
            self.mouse.position = (x, y - distance)
        elif direction == "down":
            self.mouse.position = (x, y + distance)

        await asyncio.sleep(0.2)
        self.log(f"মাউস {direction} দিকে সরানো হয়েছে।")
        return f"🖱️ মাউস {direction} দিকে সরানো হয়েছে।"

    async def mouse_click(self, button: str = "left"):
        if not self.is_active():
            return "🛑 কন্ট্রোলার সক্রিয় নেই।"

        if button == "left":
            self.mouse.click(Button.left, 1)
        elif button == "right":
            self.mouse.click(Button.right, 1)
        elif button == "double":
            self.mouse.click(Button.left, 2)

        await asyncio.sleep(0.2)
        self.log(f"মাউস ক্লিক: {button}")
        return f"🖱️ {button} ক্লিক করা হয়েছে।"

    async def scroll_cursor(self, direction: str, amount: int = 10):
        if not self.is_active():
            return "🛑 কন্ট্রোলার সক্রিয় নেই।"

        try:
            if direction == "up":
                self.mouse.scroll(0, amount)
            elif direction == "down":
                self.mouse.scroll(0, -amount)
        except Exception:
            pyautogui.scroll(amount * 100 if direction == "up" else -amount * 100)

        await asyncio.sleep(0.2)
        self.log(f"স্ক্রল করা হয়েছে: {direction}")
        return f"🖱️ {direction} দিকে স্ক্রল করা হয়েছে।"

    async def type_text(self, text: str):
        if not self.is_active():
            return "🛑 কন্ট্রোলার সক্রিয় নেই।"

        text = codecs.decode(text, "unicode_escape")

        for char in text:
            try:
                if char == "\n":
                    self.keyboard.press(Key.enter)
                    self.keyboard.release(Key.enter)
                elif char == "\t":
                    self.keyboard.press(Key.tab)
                    self.keyboard.release(Key.tab)
                elif char.isprintable():
                    self.keyboard.press(char)
                    self.keyboard.release(char)

                await asyncio.sleep(0.05)

            except Exception:
                continue

        self.log(f"টাইপ করা হয়েছে: {text}")
        return f"⌨️ লেখা সম্পন্ন হয়েছে।"

    async def press_key(self, key: str):
        if not self.is_active():
            return "🛑 কন্ট্রোলার সক্রিয় নেই।"

        if (
            key.lower() not in self.special_keys
            and key.lower() not in self.valid_keys
        ):
            return f"❌ অবৈধ কী: {key}"

        k = self.resolve_key(key)

        try:
            self.keyboard.press(k)
            self.keyboard.release(k)
        except Exception as e:
            return f"❌ কী চাপতে সমস্যা হয়েছে: {e}"

        await asyncio.sleep(0.2)
        self.log(f"কী চাপা হয়েছে: {key}")
        return f"⌨️ '{key}' কী চাপা হয়েছে।"

    async def press_hotkey(self, keys: List[str]):
        if not self.is_active():
            return "🛑 কন্ট্রোলার সক্রিয় নেই।"

        resolved = []

        for k in keys:
            if (
                k.lower() not in self.special_keys
                and k.lower() not in self.valid_keys
            ):
                return f"❌ অবৈধ কী: {k}"

            resolved.append(self.resolve_key(k))

        for k in resolved:
            self.keyboard.press(k)

        for k in reversed(resolved):
            self.keyboard.release(k)

        await asyncio.sleep(0.3)

        hotkey = " + ".join(keys)
        self.log(f"হটকি চাপা হয়েছে: {hotkey}")
        return f"⌨️ হটকি '{hotkey}' ব্যবহার করা হয়েছে।"

    async def control_volume(self, action: str):
        if not self.is_active():
            return "🛑 কন্ট্রোলার সক্রিয় নেই।"

        if action == "up":
            pyautogui.press("volumeup")
        elif action == "down":
            pyautogui.press("volumedown")
        elif action == "mute":
            pyautogui.press("volumemute")

        await asyncio.sleep(0.2)
        self.log(f"ভলিউম নিয়ন্ত্রণ: {action}")
        return f"🔊 ভলিউম {action} করা হয়েছে।"

    async def swipe_gesture(self, direction: str):
        if not self.is_active():
            return "🛑 কন্ট্রোলার সক্রিয় নেই।"

        screen_width, screen_height = pyautogui.size()
        x, y = screen_width // 2, screen_height // 2

        try:
            if direction == "up":
                pyautogui.moveTo(x, y + 200)
                pyautogui.dragTo(x, y - 200, duration=0.5)
            elif direction == "down":
                pyautogui.moveTo(x, y - 200)
                pyautogui.dragTo(x, y + 200, duration=0.5)
            elif direction == "left":
                pyautogui.moveTo(x + 200, y)
                pyautogui.dragTo(x - 200, y, duration=0.5)
            elif direction == "right":
                pyautogui.moveTo(x - 200, y)
                pyautogui.dragTo(x + 200, y, duration=0.5)
        except Exception:
            pass

        await asyncio.sleep(0.5)
        self.log(f"সোয়াইপ করা হয়েছে: {direction}")
        return f"🖱️ {direction} দিকে সোয়াইপ করা হয়েছে।"


# Global controller instance
controller = SafeController()


async def with_temporary_activation(fn, *args, **kwargs):
    print(f"🔍 TEMP ACTIVATION: {fn.__name__} | args: {args}")

    controller.activate("my_secret_token")
    result = await fn(*args, **kwargs)

    await asyncio.sleep(2)
    controller.deactivate()

    return result


@tool
async def move_cursor_tool(direction: str, distance: int = 100):
    """মাউস কার্সর নির্দিষ্ট দিকে সরায়।"""
    return await with_temporary_activation(
        controller.move_cursor, direction, distance
    )


@tool
async def mouse_click_tool(button: str = "left"):
    """মাউস ক্লিক করে।"""
    return await with_temporary_activation(
        controller.mouse_click, button
    )


@tool
async def scroll_cursor_tool(direction: str, amount: int = 10):
    """উপরে বা নিচে স্ক্রল করে।"""
    return await with_temporary_activation(
        controller.scroll_cursor, direction, amount
    )


@tool
async def type_text_tool(text: str):
    """নির্দিষ্ট লেখা টাইপ করে।"""
    return await with_temporary_activation(
        controller.type_text, text
    )


@tool
async def press_key_tool(key: str):
    """একটি নির্দিষ্ট কী চাপায়।"""
    return await with_temporary_activation(
        controller.press_key, key
    )


@tool
async def press_hotkey_tool(keys: List[str]):
    """একাধিক কী একসাথে চাপায় (যেমন Ctrl+S)।"""
    return await with_temporary_activation(
        controller.press_hotkey, keys
    )


@tool
async def control_volume_tool(action: str):
    """ভলিউম বাড়ায়, কমায় বা মিউট করে।"""
    return await with_temporary_activation(
        controller.control_volume, action
    )


@tool
async def swipe_gesture_tool(direction: str):
    """স্ক্রিনে নির্দিষ্ট দিকে সোয়াইপ করে।"""
    return await with_temporary_activation(
        controller.swipe_gesture, direction
    )