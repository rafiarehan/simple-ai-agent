# Simple AI Shop Agent

A command-line AI agent built with Python and Gemini function calling.
Made during the Big Brains Generative AI Internship.

## Tools (fictional data)
- `get_product_info(product_name)`: price
- `check_stock(product_name)`: units available
- `calculate_total(price, quantity)`: total price

## Agent loop
1. The user gives a task.
2. The model decides which tool is needed.
3. The program runs the tool and returns the result.
4. The model checks the result and decides if another tool is needed (maximum 5 rounds).
5. The model gives the final answer.

## Test cases
- A greeting (no tool)
- Keyboard price (one tool)
- Laptop price, stock and total for 2 (many tools)
- Camera availability (not in data)

## How to run
1. `pip install google-genai`
2. `python agent.py`
3. Paste your own Gemini API key when asked. Type `exit` to stop.
