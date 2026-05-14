"""
客户服务代理 - 使用 Claude 客户端工具实现
功能：查询客户信息、获取订单详情、取消订单
"""

import anthropic
import json

client = anthropic.Anthropic()
MODEL_NAME = "claude-opus-4-7"

# ============ 定义工具 ============

tools = [
    {
        "name": "get_customer_info",
        "description": "Retrieves customer information based on their customer ID. Returns the customer's name, email, and phone number.",
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "The unique identifier for the customer."
                }
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "get_order_details",
        "description": "Retrieves the details of a specific order based on the order ID. Returns the order date, status, and items.",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "The unique identifier for the order."
                }
            },
            "required": ["order_id"]
        }
    },
    {
        "name": "cancel_order",
        "description": "Cancels an order based on the order ID. Returns a confirmation of the cancellation.",
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "The unique identifier for the order to cancel."
                }
            },
            "required": ["order_id"]
        }
    }
]

# ============ 模拟数据与工具实现 ============

def get_customer_info(customer_id):
    customers = {
        "C1": {"name": "John Doe", "email": "john@example.com", "phone": "123-456-7890"},
        "C2": {"name": "Jane Smith", "email": "jane@example.com", "phone": "098-765-4321"}
    }
    return customers.get(customer_id, "Customer not found")


def get_order_details(order_id):
    orders = {
        "O1": {"id": "O1", "customer_id": "C1", "product": "Widget A", "quantity": 2, "status": "shipped", "date": "2024-01-15"},
        "O2": {"id": "O2", "customer_id": "C1", "product": "Gadget B", "quantity": 1, "status": "processing", "date": "2024-02-20"}
    }
    return orders.get(order_id, "Order not found")


def cancel_order(order_id):
    order = get_order_details(order_id)
    if order == "Order not found":
        return "Order not found"
    if order["status"] == "shipped":
        return "Cannot cancel order that has already been shipped"
    return f"Order {order_id} has been successfully cancelled"


def process_tool_call(tool_name, tool_input):
    if tool_name == "get_customer_info":
        return get_customer_info(tool_input["customer_id"])
    elif tool_name == "get_order_details":
        return get_order_details(tool_input["order_id"])
    elif tool_name == "cancel_order":
        return cancel_order(tool_input["order_id"])

# ============ 代理核心逻辑 ============

SYSTEM_PROMPT = "You are a helpful customer service agent. Use the available tools to look up customer and order information to assist customers with their inquiries."


def chat_with_agent(user_message, conversation_history=None):
    if conversation_history is None:
        conversation_history = []

    conversation_history.append({"role": "user", "content": user_message})

    response = client.messages.create(
        model=MODEL_NAME,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        tools=tools,
        messages=conversation_history
    )

    # 循环处理工具调用，直到模型给出最终回复
    while response.stop_reason == "tool_use":
        tool_use_block = next(
            block for block in response.content if block.type == "tool_use"
        )
        tool_name = tool_use_block.name
        tool_input = tool_use_block.input

        print(f"  [调用工具] {tool_name}({json.dumps(tool_input, ensure_ascii=False)})")

        tool_result = process_tool_call(tool_name, tool_input)

        conversation_history.append({"role": "assistant", "content": response.content})
        conversation_history.append({
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": tool_use_block.id,
                    "content": json.dumps(tool_result)
                }
            ]
        })

        response = client.messages.create(
            model=MODEL_NAME,
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=tools,
            messages=conversation_history
        )

    # 提取最终文本响应
    final_response = next(
        (block.text for block in response.content if hasattr(block, "text")),
        None
    )

    conversation_history.append({"role": "assistant", "content": response.content})
    return final_response, conversation_history

# ============ 运行测试 ============

if __name__ == "__main__":
    print("=" * 50)
    print("客户服务代理 - 测试")
    print("=" * 50)

    # 测试 1：查询客户信息
    print("\n--- 测试 1：查询客户信息 ---")
    response, history = chat_with_agent("Can you tell me about customer C1?")
    print(f"代理回复: {response}")

    # 测试 2：查询订单详情
    print("\n--- 测试 2：查询订单详情 ---")
    response, history = chat_with_agent("What's the status of order O1?")
    print(f"代理回复: {response}")

    # 测试 3：取消订单（可取消）
    print("\n--- 测试 3：取消订单 ---")
    response, history = chat_with_agent("I'd like to cancel order O2")
    print(f"代理回复: {response}")

    # 测试 4：尝试取消已发货的订单
    print("\n--- 测试 4：尝试取消已发货的订单 ---")
    response, history = chat_with_agent("Cancel order O1 please")
    print(f"代理回复: {response}")
