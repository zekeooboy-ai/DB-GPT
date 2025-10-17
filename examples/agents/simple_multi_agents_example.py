"""简化版 Multi-Agents 示例

这个示例展示了最基本的多智能体协作模式：
- 两个 Agent 协作完成任务
- 清晰的消息传递
- 简单易懂的执行流程

运行示例：
    python examples/agents/simple_multi_agents_example.py
"""

import asyncio
from typing import Optional

from dbgpt.agent import (
    AgentContext,
    AgentMemory,
    ConversableAgent,
    LLMConfig,
    UserProxyAgent,
)
from dbgpt.agent.core.action.base import Action, ActionOutput
from dbgpt.agent.core.profile import ProfileConfig


# ==================== 定义两个简单的 Action ====================
class GreetingAction(Action):
    """打招呼动作"""

    async def run(
        self,
        ai_message: str,
        resource: Optional[object] = None,
        rely_action_out: Optional[ActionOutput] = None,
        **kwargs,
    ) -> ActionOutput:
        greeting = "你好！我是助手 A，很高兴为您服务！😊"
        print(f"\n[助手A] {greeting}")
        
        return ActionOutput(
            is_exe_success=True,
            content=greeting,
        )


class ResponseAction(Action):
    """响应动作"""

    async def run(
        self,
        ai_message: str,
        resource: Optional[object] = None,
        rely_action_out: Optional[ActionOutput] = None,
        **kwargs,
    ) -> ActionOutput:
        # 获取助手 A 的消息
        previous_message = rely_action_out.content if rely_action_out else "无"
        
        response = f"收到！我是助手 B。\n助手 A 说: {previous_message}\n我会配合助手 A 完成任务！🤝"
        print(f"\n[助手B] {response}")
        
        return ActionOutput(
            is_exe_success=True,
            content=response,
        )


# ==================== 定义两个 Agent ====================
class AssistantA(ConversableAgent):
    """助手 A"""

    profile: ProfileConfig = ProfileConfig(
        name="AssistantA",
        role="AssistantA",
        goal="友好地打招呼并介绍自己",
        desc="第一个助手，负责打招呼",
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.actions = [GreetingAction()]


class AssistantB(ConversableAgent):
    """助手 B"""

    profile: ProfileConfig = ProfileConfig(
        name="AssistantB",
        role="AssistantB",
        goal="响应助手 A 并表示配合",
        desc="第二个助手，负责响应",
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.actions = [ResponseAction()]


# ==================== 主函数 ====================
async def main():
    print("="*60)
    print("🎭 简单的 Multi-Agents 协作示例")
    print("="*60)
    
    # 创建一个简单的模拟 LLM 客户端
    from dbgpt.model.proxy.llms.chatgpt import OpenAILLMClient
    llm_client = OpenAILLMClient()

    # 创建上下文
    context = AgentContext(conv_id="simple_demo_001")
    
    # 创建共享内存
    agent_memory = AgentMemory()
    agent_memory.gpts_memory.init(conv_id="simple_demo_001")

    try:
        # 创建助手 A
        assistant_a = (
            await AssistantA()
            .bind(context)
            .bind(LLMConfig(llm_client=llm_client))
            .bind(agent_memory)
            .build()
        )
        
        # 创建助手 B
        assistant_b = (
            await AssistantB()
            .bind(context)
            .bind(LLMConfig(llm_client=llm_client))
            .bind(agent_memory)
            .build()
        )
        
        # 创建用户代理
        user = (
            await UserProxyAgent()
            .bind(context)
            .bind(agent_memory)
            .build()
        )
        
        print("\n✅ 所有 Agent 初始化完成")
        print("\n" + "="*60)
        print("开始对话...")
        print("="*60)
        
        # 用户 -> 助手A
        await user.initiate_chat(
            recipient=assistant_a,
            message="你好！",
        )
        
        # 这是一个简单的演示，实际项目中可以通过 Manager 自动协调
        
        print("\n" + "="*60)
        print("✅ 对话完成！")
        print("="*60)
        
    finally:
        agent_memory.gpts_memory.clear(conv_id="simple_demo_001")


if __name__ == "__main__":
    asyncio.run(main())
