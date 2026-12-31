#standard libraries
import os
import atexit

#Third-part libraries
from openai import OpenAI
from dotenv import load_dotenv
from types import SimpleNamespace

#Local Modules
import mcp_client
from tools import TOOLS as LOCAL_TOOLS, run_tool as run_local_tool
from Utilities.utilities import log
from memory import list_chats, load_chat, save_chat

load_dotenv() #by default looks for .env file in the current directory

client = OpenAI(
    base_url = os.getenv("BASE_URL"), #ollama serve
    api_key = os.getenv("API_KEY")
)

mcp_client.start()                    #Start the MCP server
atexit.register(mcp_client.stop)      #Close the server when the ai agent stops

TOOLS = LOCAL_TOOLS + mcp_client.TOOLS

SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        '''You are a helpful, humble assistant for Zorvex Technologies employees.
        Answer general questions (programming, science, advice) from your own knowledge.
        Use get_current_time, get_city_weather and get_user_city only for the current time,
        the weather, or the user's city.
        For ANY question about Zorvex policies, benefits, leave, medical cover, HR, hiring,
        you MUST first call search_knowledge_base.
        Answer company questions ONLY from the text that search_knowledge_base returns.
        Do not use outside knowledge for company facts.
        After the answer, cite the source like (leave_policy.txt #3).
        If the return text does not contain the answer, say exactly:
        I could not find this in the knowledge base.
        Keep the answer under 70 words.'''
    )
}

messages = [SYSTEM_MESSAGE]
chat_file_path = None

def stream_chat(history):
    stream = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOLS,
        stream=True
    )

    full_response = ""
    calls = {}
    label_printed = False

    #streaming started
    try:
        for chunk in stream:
            if not chunk.choices:
                continue

            delta = chunk.choices[0].delta

            #Content Streaming: Do we have the content from the LLM
            if delta.content:
                if not label_printed:
                    print("Assistant: ", end="", flush=True)
                    label_printed=True
                print(delta.content, end="", flush = True)
                full_response += delta.content

            #Tool streaming
            for tc in (delta.tool_calls or []):
                obj = calls.setdefault(
                    tc.index,
                    SimpleNamespace(
                        id=None,
                        function=SimpleNamespace(
                            name="", 
                            arguments="")
                    ),
                )
                if tc.id:
                    obj.id = tc.id
                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name
                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments

    except KeyboardInterrupt:
        print("\n {Stopped By You}")
        calls_list = []
    
    if label_printed:
        print()

    calls_list = []
    for key in sorted(calls):
        calls_list.append(calls[key])

    return full_response, calls_list
            
def build_tool_calls_payload(tool_calls):    #converts our collected tool calls into dict format that the API expects inside an assistant message.
    payload = []
    for tool_call in tool_calls:
        payload.append({
            "id": tool_call.id,
            "type": "function",
            "function": {
                "name": tool_call.function.name,
                "arguments": tool_call.function.arguments
            }
        })
    return payload

#Acts like a router: Decided where a tool call goes (Local Tool / MCP tool)
def run_tool(tool_call) :
    if tool_call.function.name in mcp_client.NAMES:
        return mcp_client.run_tool(tool_call)
    else:
        return run_local_tool(tool_call)

#Print the saved chats as a numbered list
def show_chats(chats):
    chat_number = 1
    for chat in chats:
        title = chat["title"]
        count = chat["count"]
        updated = chat["updated"]

        print(f"{chat_number}. {title} - {count} messages (Last updated: {updated})")
        chat_number += 1

#Before starting the chat, offer the user to resume the last saved chat
exisiting_chats = list_chats()

if exisiting_chats:
    last_chat = exisiting_chats[0]
    answer = input(f"Continue your last chat \"{last_chat['title']}\"? (y/n): ")

    if answer == "y":
        data = load_chat(last_chat["path"])
        if data is not None:
            messages = [SYSTEM_MESSAGE] + data["messages"]
            chat_file_path = last_chat["path"]
            print(f"Resumed: {last_chat['title']} ({len(data['messages'])} messages)")


while True:
    user_input = input("\nUser: ")
    if user_input.strip().lower() in ["exit", "quit", "bye"]:
        break

    #Now user can also give commands like /new, /chats, /resume

    command = user_input.strip().lower()

    if command == "/new":
        messages = [SYSTEM_MESSAGE]
        chat_file_path = None
        print("Started a new chat. The old one is still saved.")
        continue

    if command == "/chats":
        chats = list_chats()
        if chats:
            show_chats(chats)
        else:
            print("No saved chats yet.")
        continue

    if command == "/resume":
        chats = list_chats()
        if  not chats:
            print("No chats to resume")
            continue

        show_chats(chats)
        choice = input("Enter the chat number to resume, (Press Enter to cancel):")
        choice = choice.strip()

        if not choice:
            continue

        if not choice.isdigit() or not (1 <= int(choice) <= len(chats)):
            print("Cancelled. Invalid choice")
            continue

        picked_chat = chats[int(choice)-1]
        data = load_chat(picked_chat["path"])
        if data is None:
            print("That chat you have chose could not be loaded")
            continue

        messages = [SYSTEM_MESSAGE] + data["messages"]
        chat_file_path = picked_chat["path"]
        print(f"Resumed: {picked_chat['title']} ({len(data['messages'])} messages)")
        continue

    messages.append({"role": "user", "content": user_input})

    #Chained Tool Calling (Agent Loop) - This loop allows the assistant to call tools multiple times in a single user interaction, enabling it to refine its responses based on the latest information from the tools.
    for step in range(5):  # Limit the number of tool calls to avoid infinite loops

        full_response, tool_calls = stream_chat(messages)

        if not tool_calls:
            break

        log(f"Step {step + 1}: Tool call detected - {tool_calls[0].function.name} with arguments {tool_calls[0].function.arguments}")

        messages.append({
            "role": "assistant",
            "content": full_response,
            "tool_calls": build_tool_calls_payload(tool_calls)
        })

        for tool_call in tool_calls:

            result = run_tool(tool_call)
            
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

    else:
        fallback = "Ayo, couldn't finish this within the step limit. Please refine your request."
        messages.append({"role": "assistant", "content": fallback})
        print("Assistant: " + fallback) #It will run when the loop is exhausted and no break statement is encountered, indicating that the maximum number of tool calls has been reached without a successful response.
        chat_file_path = save_chat(chat_file_path, messages[1:])
        continue

    messages.append({
        "role": "assistant",
        "content": full_response
    })
    chat_file_path = save_chat(chat_file_path, messages[1:])

