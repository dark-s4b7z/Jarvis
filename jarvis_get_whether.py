import os
import requests
import logging
from dotenv import load_dotenv
from livekit.agents import function_tool
from langchain.tools import tool

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def get_current_city():
    try:
        response = requests.get("https://ipinfo.io", timeout=5)
        data = response.json()
        return data.get("city", "Unknown")
    except Exception:
        return "Unknown"


@tool
async def get_weather(city: str = "") -> str:
    """
    নির্দিষ্ট শহরের বর্তমান আবহাওয়ার তথ্য প্রদান করে।

    ব্যবহারকারী যদি আবহাওয়া, বৃষ্টি, তাপমাত্রা, আর্দ্রতা বা বাতাসের গতি
    সম্পর্কে জানতে চায়, তখন এই tool ব্যবহার করো।

    যদি কোনো শহরের নাম না দেওয়া হয়, তাহলে স্বয়ংক্রিয়ভাবে বর্তমান শহর শনাক্ত করা হবে।

    উদাহরণ:
    - "আজকের আবহাওয়া কেমন?"
    - "ঢাকার আবহাওয়া বলো"
    - "চট্টগ্রামে কি বৃষ্টি হবে?"
    """

    api_key = os.getenv("OPENWEATHER_API_KEY")

    if not api_key:
        logger.error("OpenWeather API key পাওয়া যায়নি।")
        return "OpenWeather API key পাওয়া যায়নি। অনুগ্রহ করে .env ফাইলে OPENWEATHER_API_KEY সেট করুন।"

    if not city:
        city = await get_current_city()

    logger.info(f"{city} শহরের আবহাওয়ার তথ্য সংগ্রহ করা হচ্ছে।")

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": api_key,
        "units": "metric",
    }

    try:
        response = requests.get(url, params=params, timeout=10)

        if response.status_code != 200:
            logger.error(
                f"OpenWeather API error: {response.status_code} - {response.text}"
            )
            return f"{city} শহরের আবহাওয়ার তথ্য পাওয়া যায়নি। অনুগ্রহ করে শহরের নাম সঠিক আছে কিনা যাচাই করুন।"

        data = response.json()

        weather = data["weather"][0]["description"].title()
        temperature = data["main"]["temp"]
        humidity = data["main"]["humidity"]
        wind_speed = data["wind"]["speed"]

        result = (
            f"{city} শহরের বর্তমান আবহাওয়া:\n"
            f"• অবস্থা: {weather}\n"
            f"• তাপমাত্রা: {temperature}°C\n"
            f"• আর্দ্রতা: {humidity}%\n"
            f"• বাতাসের গতি: {wind_speed} মিটার/সেকেন্ড"
        )

        logger.info(f"আবহাওয়ার তথ্য:\n{result}")
        return result

    except Exception as e:
        logger.exception(f"আবহাওয়ার তথ্য সংগ্রহ করতে সমস্যা হয়েছে: {e}")
        return "আবহাওয়ার তথ্য সংগ্রহ করতে একটি সমস্যা হয়েছে।"