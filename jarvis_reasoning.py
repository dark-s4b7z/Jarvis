from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_react_agent, AgentExecutor
from dotenv import load_dotenv

from Jarvis_google_search import google_search, get_current_datetime
from jarvis_get_whether import get_weather
from Jarvis_window_CTRL import open_app, close_app, folder_file
from Jarvis_file_opner import Play_file
from keyboard_mouse_CTRL import (
    move_cursor_tool,
    mouse_click_tool,
    scroll_cursor_tool,
    type_text_tool,
    press_key_tool,
    swipe_gesture_tool,
    press_hotkey_tool,
    control_volume_tool,
)

from langchain import hub
from livekit.agents import function_tool

load_dotenv()


@function_tool(
    name="thinking_capability",
    description=(
        "ব্যবহারকারীর অনুরোধ বুঝে প্রয়োজনীয় tool ব্যবহার করে কাজ সম্পন্ন করে। "
        "কিছু লিখতে বা তৈরি করতে বলা হলে, কোথায় লিখতে হবে তা উল্লেখ না থাকলে "
        "স্বয়ংক্রিয়ভাবে Notepad খুলে সেখানে লেখা শুরু করে। "
        "এই tool গুগল সার্চ, আবহাওয়া, অ্যাপ খোলা বা বন্ধ করা, "
        "ফাইল খোলা, মাউস ও কিবোর্ড নিয়ন্ত্রণসহ বিভিন্ন কাজ করতে পারে। "
        "চূড়ান্ত উত্তর সবসময় বাংলায় প্রদান করবে।"
    ),
)
async def thinking_capability(query: str) -> dict:
    """
    LangChain-ভিত্তিক reasoning ও action tool।
    ব্যবহারকারীর অনুরোধ বুঝে উপযুক্ত tool ব্যবহার করে কাজ সম্পন্ন করে।
    """

    # Reasoning model
    # system_message ব্যবহার করা হচ্ছে না, কারণ এটি অনেক সময় tool calling-এ সমস্যা করে।
    model = ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        temperature=0,
    )

    # Default ReAct prompt (tool calling-এর জন্য সবচেয়ে স্থিতিশীল)
    prompt = hub.pull("hwchase17/react")

    # Available tools
    tools = [
        google_search,
        get_current_datetime,
        get_weather,
        open_app,
        close_app,
        folder_file,
        Play_file,
        move_cursor_tool,
        mouse_click_tool,
        scroll_cursor_tool,
        type_text_tool,
        press_key_tool,
        press_hotkey_tool,
        control_volume_tool,
        swipe_gesture_tool,
    ]

    # Create ReAct agent
    agent = create_react_agent(
        llm=model,
        tools=tools,
        prompt=prompt,
    )

    # Agent executor
    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True,
    )

    try:
        # Tool ব্যবহারের জন্য স্পষ্ট নির্দেশনা
        result = await executor.ainvoke(
            {
                "input": (
                    "প্রয়োজনে অবশ্যই উপযুক্ত tool ব্যবহার করে কাজ সম্পন্ন করো। "
                    "যদি তথ্য খুঁজতে হয়, google_search ব্যবহার করো। "
                    "যদি আবহাওয়া জানতে হয়, get_weather ব্যবহার করো। "
                    "যদি সফটওয়্যার খুলতে হয়, open_app ব্যবহার করো। "
                    "যদি সফটওয়্যার বন্ধ করতে হয়, close_app ব্যবহার করো। "
                    "যদি ফাইল বা ফোল্ডার খুলতে হয়, Play_file বা folder_file ব্যবহার করো। "
                    "যদি মাউস বা কিবোর্ড নিয়ন্ত্রণ করতে হয়, সংশ্লিষ্ট tool ব্যবহার করো। "
                    "চূড়ান্ত উত্তর অবশ্যই বাংলায় দাও। "
                    f"ব্যবহারকারীর অনুরোধ: {query}"
                )
            }
        )

        # Clean output
        if isinstance(result, dict):
            if "output" in result:
                return {"output": result["output"]}
            return result

        return {"output": str(result)}

    except Exception as e:
        return {
            "error": f"কাজ সম্পন্ন করতে সমস্যা হয়েছে: {str(e)}"
        }