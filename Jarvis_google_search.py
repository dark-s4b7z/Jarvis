import os
import requests
import logging
from datetime import datetime

from dotenv import load_dotenv
from langchain.tools import tool

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@tool
async def google_search(query: str) -> str:
    """
    গুগলে অনুসন্ধান করে শীর্ষ ৩টি ফলাফলের শিরোনাম ও সংক্ষিপ্ত বিবরণ প্রদান করে।

    ব্যবহারকারী যখন কোনো তথ্য খুঁজতে বলে, তখন এই tool ব্যবহার করো।

    উদাহরণ:
    - "বাংলাদেশের রাজধানী কী?"
    - "Python সম্পর্কে তথ্য খুঁজে দাও"
    - "OpenAI কী?"
    """

    logger.info(f"অনুসন্ধান করা হচ্ছে: {query}")

    api_key = os.getenv("GOOGLE_SEARCH_API_KEY")
    search_engine_id = os.getenv("SEARCH_ENGINE_ID")

    if not api_key or not search_engine_id:
        missing = []
        if not api_key:
            missing.append("GOOGLE_SEARCH_API_KEY")
        if not search_engine_id:
            missing.append("SEARCH_ENGINE_ID")

        return (
            "কিছু প্রয়োজনীয় environment variable পাওয়া যায়নি: "
            + ", ".join(missing)
        )

    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": api_key,
        "cx": search_engine_id,
        "q": query,
        "num": 3,
    }

    try:
        logger.info("Google Custom Search API-তে অনুরোধ পাঠানো হচ্ছে...")
        response = requests.get(url, params=params, timeout=10)
    except requests.exceptions.RequestException as e:
        logger.error(f"অনুরোধ ব্যর্থ হয়েছে: {e}")
        return f"গুগল অনুসন্ধান করতে সমস্যা হয়েছে: {e}"

    if response.status_code != 200:
        logger.error(
            f"Google API error: {response.status_code} - {response.text}"
        )
        return (
            f"Google Search API-তে সমস্যা হয়েছে: "
            f"{response.status_code}"
        )

    data = response.json()
    results = data.get("items", [])

    if not results:
        logger.info("কোনো ফলাফল পাওয়া যায়নি।")
        return "কোনো ফলাফল পাওয়া যায়নি।"

    # Speech-friendly Bangla output
    formatted = "শীর্ষ ফলাফলগুলো হলো:\n\n"

    for i, item in enumerate(results, start=1):
        title = item.get("title", "শিরোনাম পাওয়া যায়নি")
        snippet = item.get("snippet", "").strip().replace("\n", " ")

        formatted += (
            f"{i}. {title}\n"
            f"{snippet}\n\n"
        )

    logger.info("গুগল অনুসন্ধান সফলভাবে সম্পন্ন হয়েছে।")
    return formatted.strip()


@tool
async def get_current_datetime() -> str:
    """
    বর্তমান তারিখ ও সময় প্রদান করে।

    ব্যবহারকারী যখন সময়, তারিখ বা আজ কী বার জানতে চায়,
    তখন এই tool ব্যবহার করো।

    উদাহরণ:
    - "এখন কয়টা বাজে?"
    - "আজকের তারিখ কী?"
    - "আজ কী বার?"
    """

    now = datetime.now()

    # Example: 11 May 2026, 12:45 AM
    formatted = now.strftime("%d %B %Y, %I:%M %p")

    return formatted