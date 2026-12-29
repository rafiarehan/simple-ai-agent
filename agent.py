import json
import os
import time
from getpass import getpass
from google import genai

api_key = os.environ.get("GEMINI_API_KEY") or getpass("Paste your API key (hidden): ")
client = genai.Client(api_key=api_key)

# Fictional data
PRODUCTS = {
    "laptop": {"price": 90000, "stock": 5},
    "mouse": {"price": 1500, "stock": 0},
    "keyboard": {"price": 3000, "stock": 12},
}


def get_product_info(product_name):
    item = PRODUCTS.get(product_name.strip().lower())
    return {"price_pkr": item["price"]} if item else {"error": "Product not found"}


def check_stock(product_name):
    item = PRODUCTS.get(product_name.strip().lower())
    return {"units_available": item["stock"]} if item else {"error": "Product not found"}


def calculate_total(price, quantity):
    return {"total_pkr": price * quantity}


TOOLS = {
    "get_product_info": get_product_info,
    "check_stock": check_stock,
    "calculate_total": calculate_total,
}


def tool(name, description, properties):
    return {
        "type": "function",
        "name": name,
        "description": description,
        "parameters": {"type": "object", "properties": properties, "required": list(properties)},
    }


text = {"type": "string"}
number = {"type": "number"}
SCHEMAS = [
    tool("get_product_info", "Gets the price of a product.", {"product_name": text}),
    tool("check_stock", "Checks how many units are available.", {"product_name": text}),
    tool("calculate_total", "Calculates price times quantity.", {"price": number, "quantity": number}),
]

INSTRUCTIONS = (
    "You are a shop assistant. Use the tools for product price, stock and totals. "
    "Never invent product information. If a tool cannot find it, say it is not "
    "available. Answer in simple words."
)


def send(data, previous_id):
    for attempt in range(3):
        try:
            return client.interactions.create(
                model="gemini-3.5-flash",
                system_instruction=INSTRUCTIONS,
                input=data,
                tools=SCHEMAS,
                previous_interaction_id=previous_id,
            )
        except Exception as error:
            if attempt == 2:
                raise
            print("Problem, trying again...", type(error).__name__)
            time.sleep(5)


memory = None  # id of the last reply, so the agent remembers the chat


def run_agent(task):
    global memory
    print("\nUser:", task)
    reply = send(task, memory)

    for round_number in range(1, 6):  # agent loop, maximum 5 rounds
        calls = [s for s in reply.steps if s.type == "function_call"]
        if not calls:
            break
        results = []
        for call in calls:
            print(f"Step {round_number} - Agent uses: {call.name}({call.arguments})")
            function = TOOLS.get(call.name)
            result = function(**call.arguments) if function else {"error": "Unknown tool"}
            print("          Result:", result)
            results.append({
                "type": "function_result",
                "name": call.name,
                "call_id": call.id,
                "result": [{"type": "text", "text": json.dumps(result)}],
            })
        reply = send(results, reply.id)

    memory = reply.id
    print("Agent:", reply.output_text or "I could not finish this task.")


def safe_run(task):
    try:
        run_agent(task)
    except Exception as error:
        print("Error:", error)


for task in [
    "Hello, what can you do?",                      # no tool
    "What is the price of the keyboard?",           # one tool
    "Tell me the laptop price, check if it is available and calculate the price for 2 units.",  # many tools
    "Is a camera available?",                       # not in data
]:
    safe_run(task)

while True:
    task = input("\nGive a task (or type exit): ").strip()
    if task.lower() == "exit":
        break
    if task:
        safe_run(task)
