# Multi-Agents 示例说明

这个目录包含了 DB-GPT Multi-Agents（多智能体）系统的示例代码。

## 📚 示例列表

### 1. 🎯 完整示例：数据分析协作
**文件**: `multi_agents_data_analysis_example.py`

这是一个完整的、生产级的示例，展示了如何使用多个专业 Agent 协作完成复杂任务。

#### 参与的 Agent:
- **DataCollectorAgent**: 数据收集专家
- **DataAnalystAgent**: 数据分析专家
- **ReportWriterAgent**: 报告撰写专家
- **AnalysisManager**: 协调管理器

#### 工作流程:
```
用户请求
    ↓
[AnalysisManager 接收并协调]
    ↓
1. DataCollectorAgent 收集销售数据
    ↓
2. DataAnalystAgent 分析数据，提取洞察
    ↓
3. ReportWriterAgent 生成专业报告
    ↓
返回最终报告给用户
```

#### 运行方式:
```bash
# 设置 API Key (选择其一)
export OPENAI_API_KEY=sk-xxx
# 或
export SILICONFLOW_API_KEY=sk-xxx

# 运行示例
python examples/agents/multi_agents_data_analysis_example.py
```

#### 输出示例:
```markdown
# 电商销售数据分析报告

## 📋 执行摘要
本报告分析了电商平台的销售数据...

## 📊 数据概览
- 总销售额: 610,000 元
- 总销售量: 498 件
- 最畅销产品: 手机

## 💡 关键洞察
1. 手机表现最佳，贡献了最大销售额
2. 平均单价处于中等价位
...
```

---

### 2. 🎭 简化示例：基础协作
**文件**: `simple_multi_agents_example.py`

这是一个简化的示例，用于理解 Multi-Agents 的基本概念。

#### 参与的 Agent:
- **AssistantA**: 第一个助手
- **AssistantB**: 第二个助手

#### 运行方式:
```bash
python examples/agents/simple_multi_agents_example.py
```

---

### 3. 📋 现有示例

#### `auto_plan_agent_dialogue_example.py`
使用 `AutoPlanChatManager` 自动规划和执行任务。

```bash
export SILICONFLOW_API_KEY=sk-xxx
python examples/agents/auto_plan_agent_dialogue_example.py
```

#### `single_agent_dialogue_example.py`
单个 Agent 对话示例。

#### `react_agent_example.py`
使用 ReAct 模式的 Agent 示例。

---

## 🔑 核心概念

### Agent 的组成部分

```python
class MyAgent(ConversableAgent):
    # 1. Profile - Agent 的身份信息
    profile: ProfileConfig = ProfileConfig(
        name="MyAgent",           # 名称
        role="MyRole",            # 角色
        goal="完成某个目标",      # 目标
        desc="Agent 描述"         # 描述
    )
    
    # 2. Actions - Agent 可执行的动作
    def __init__(self):
        self.actions = [MyAction()]
    
    # 3. Memory - Agent 的记忆
    # 通过 bind(agent_memory) 绑定
    
    # 4. LLM - Agent 的大脑
    # 通过 bind(LLMConfig) 绑定
```

### Action 的实现

```python
class MyAction(Action):
    async def run(
        self,
        ai_message: str,              # LLM 生成的消息
        resource: Optional[object],   # 可用资源
        rely_action_out: Optional[ActionOutput],  # 依赖的输出
        **kwargs,
    ) -> ActionOutput:
        # 执行具体逻辑
        result = do_something()
        
        return ActionOutput(
            is_exe_success=True,      # 是否成功
            content=result,           # 结果内容
            view=f"显示内容: {result}" # 用户可见的内容
        )
```

### Agent 间通信

```python
# Agent A 发送消息给 Agent B
await agent_a.send(
    message=AgentMessage(content="你好"),
    recipient=agent_b,
    request_reply=True  # 是否请求回复
)

# Agent B 接收并处理消息
# receive() 方法会自动调用 generate_reply()
```

---

## 🏗️ Multi-Agents 架构模式

### 1. 顺序执行模式
```
Agent1 → Agent2 → Agent3 → 结果
```
适合：数据处理流水线、多步骤任务

### 2. 并行执行模式
```
        ┌→ Agent1 ┐
Manager ┼→ Agent2 ┼→ 汇总结果
        └→ Agent3 ┘
```
适合：独立任务、信息收集

### 3. 对话模式
```
Agent1 ⇄ Agent2 ⇄ Agent3
   ↕        ↕        ↕
      User (UserProxyAgent)
```
适合：需要多轮交互、协商的任务

### 4. 规划执行模式
```
PlannerAgent (制定计划)
      ↓
ManagerAgent (分配任务)
      ↓
  [执行团队]
Agent1 + Agent2 + Agent3
      ↓
  汇总结果
```
适合：复杂的、需要动态规划的任务

---

## 🎨 自定义 Agent 的步骤

### 1. 定义 Action
```python
class MyCustomAction(Action):
    @property
    def ai_out_schema(self) -> str:
        """定义期望的输出格式"""
        return "请按 JSON 格式返回..."
    
    async def run(self, ai_message: str, **kwargs) -> ActionOutput:
        """实现具体逻辑"""
        # 你的代码
        return ActionOutput(is_exe_success=True, content="结果")
```

### 2. 定义 Agent
```python
class MyCustomAgent(ConversableAgent):
    profile: ProfileConfig = ProfileConfig(
        name="MyAgent",
        role="MyRole",
        goal="我的目标",
        desc="我的描述"
    )
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.actions = [MyCustomAction()]
```

### 3. 使用 Agent
```python
agent = (
    await MyCustomAgent()
    .bind(context)
    .bind(LLMConfig(llm_client=llm_client))
    .bind(agent_memory)
    .build()
)
```

---

## 📊 完整的执行流程

```
1. 用户发起请求
   ↓
2. UserProxyAgent 接收请求
   ↓
3. ManagerAgent 接收并分析任务
   ↓
4. PlannerAgent (可选) 制定执行计划
   ↓
5. ManagerAgent 选择合适的 Agent
   ↓
6. 专业 Agent 执行任务
   - thinking(): LLM 思考
   - review(): 审核
   - act(): 执行动作
   - verify(): 验证结果
   ↓
7. 传递结果给下一个 Agent (如果需要)
   ↓
8. 返回最终结果给用户
```

---

## 🔧 调试技巧

### 1. 启用追踪
```python
from dbgpt.util.tracer import initialize_tracer

initialize_tracer("/tmp/trace.jsonl", create_system_app=True)
```

### 2. 查看追踪日志
```bash
cat /tmp/trace.jsonl | jq .
```

### 3. 启用详细日志
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 💡 最佳实践

1. **清晰的 Agent 职责**: 每个 Agent 应该有明确的、单一的职责
2. **合理的依赖关系**: 避免循环依赖，保持数据流向清晰
3. **错误处理**: 在 Action 中处理异常，返回明确的失败信息
4. **共享内存**: 使用 AgentMemory 在 Agent 间共享上下文
5. **输出格式**: 定义清晰的 `ai_out_schema` 帮助 LLM 生成正确格式
6. **测试**: 先用模拟数据测试，再接入真实 LLM

---

## 🚀 进阶主题

### 1. 动态 Agent 选择
使用 `ManagerAgent.select_speaker()` 根据任务动态选择 Agent。

### 2. 工具调用
使用 `ToolAssistantAgent` 让 Agent 调用外部工具。

### 3. 资源绑定
使用 `.bind(Resource)` 让 Agent 访问数据库、知识库等。

### 4. 多轮对话
使用 `rely_messages` 传递历史对话上下文。

---

## 📚 相关文档

- [DB-GPT 官方文档](http://docs.dbgpt.cn/)
- [Agent 模块文档](http://docs.dbgpt.cn/docs/modules/agent)
- [AWEL 工作流](http://docs.dbgpt.cn/docs/awel/awel)

---

## ❓ 常见问题

### Q: 如何让 Agent 访问数据库？
A: 使用 `DatabaseResource` 并通过 `.bind(resource)` 绑定。

### Q: Agent 之间如何传递数据？
A: 通过 `ActionOutput` 的 `content` 字段，下一个 Agent 在 `run()` 方法中通过 `rely_action_out` 参数接收。

### Q: 如何控制 Agent 执行顺序？
A: 使用 `ManagerAgent` 的 `select_speaker()` 方法，或使用 `AutoPlanChatManager` 自动规划。

### Q: 如何调试 Agent 执行过程？
A: 启用追踪（tracer），查看生成的 JSON 日志文件。

---

## 🤝 贡献

欢迎提交新的示例和改进建议！

---

*DB-GPT Multi-Agents - 让 AI 协作更简单* 🚀
