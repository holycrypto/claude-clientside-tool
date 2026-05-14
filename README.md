# 客户服务代理 - 使用客户端工具实现

基于 Claude API 和客户端工具（Client-side Tools）构建的客户服务聊天代理。

## 实现思路

核心流程是一个 **工具调用循环**：

1. 用户发送消息给 Claude
2. Claude 判断是否需要调用工具，如果需要则返回 `tool_use` 请求
3. 客户端执行对应的工具函数，将结果作为 `tool_result` 返回给 Claude
4. Claude 根据工具返回的数据生成最终回复
5. 如果还需要更多信息，重复步骤 2-4

```
用户输入 → Claude → 需要工具? → 是 → 执行工具 → 返回结果 → Claude → 最终回复
                         ↓
                        否 → 直接回复
```

### 关键设计

- **工具定义**：通过 JSON Schema 描述工具的名称、用途和参数，Claude 会根据上下文自动决定调用哪个工具
- **客户端执行**：工具逻辑在本地运行（模拟数据），实际场景中可替换为数据库查询或 API 调用
- **多轮循环**：通过 `while response.stop_reason == "tool_use"` 支持一次对话中多次工具调用

## 支持的功能

| 工具 | 说明 |
|------|------|
| `get_customer_info` | 根据客户 ID 查询客户信息 |
| `get_order_details` | 根据订单 ID 查询订单详情 |
| `cancel_order` | 取消订单（已发货的订单无法取消） |

## 使用方法

### 1. 安装依赖

```bash
pip install anthropic
```

### 2. 设置 API Key

```bash
export ANTHROPIC_API_KEY="你的API密钥"
```

### 3. 运行

```bash
python agent.py
```

运行后会自动执行 4 个测试场景：查询客户、查询订单、取消订单、尝试取消已发货订单。

## 扩展方向

- 将模拟数据替换为真实数据库或 API
- 添加交互式对话模式（`input()` 循环）
- 增加更多工具（退款、修改地址等）
- 添加错误处理和重试机制
