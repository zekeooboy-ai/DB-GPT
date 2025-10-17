"""Multi-Agents 数据分析协作示例

这个示例展示了如何使用多个专业 Agent 协作完成一个复杂的数据分析任务：
1. DataCollectorAgent - 负责收集数据
2. DataAnalystAgent - 负责分析数据
3. ReportWriterAgent - 负责生成报告
4. ManagerAgent - 负责协调整个流程

场景：分析某电商网站的销售数据，生成分析报告

运行示例：
    export OPENAI_API_KEY=sk-xxx
    # 或者使用其他 LLM 服务
    export SILICONFLOW_API_KEY=sk-xxx
    
    python examples/agents/multi_agents_data_analysis_example.py
"""

import asyncio
import os
from typing import List, Optional, Tuple

from dbgpt.agent import (
    Agent,
    AgentContext,
    AgentMemory,
    AgentMessage,
    ConversableAgent,
    LLMConfig,
    UserProxyAgent,
)
from dbgpt.agent.core.action.base import Action, ActionOutput
from dbgpt.agent.core.base_team import ManagerAgent
from dbgpt.agent.core.profile import DynConfig, ProfileConfig
from dbgpt.core import ModelMessageRoleType
from dbgpt.util.tracer import initialize_tracer

# 初始化追踪
initialize_tracer(
    "/tmp/multi_agents_data_analysis_trace.jsonl", create_system_app=True
)


# ==================== 1. 定义数据收集 Action ====================
class DataCollectionAction(Action):
    """数据收集动作"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._ai_out_schema = """
        请按照以下格式返回收集到的数据：
        ```json
        {
            "status": "success/failed",
            "data": [
                {"product": "产品名", "sales": 销售额, "quantity": 数量},
                ...
            ],
            "summary": "数据收集总结"
        }
        ```
        """

    @property
    def ai_out_schema(self) -> str:
        return self._ai_out_schema

    async def run(
        self,
        ai_message: str,
        resource: Optional[object] = None,
        rely_action_out: Optional[ActionOutput] = None,
        **kwargs,
    ) -> ActionOutput:
        """执行数据收集"""
        print(f"\n[DataCollectionAction] 正在执行数据收集...")
        
        # 模拟收集电商销售数据
        mock_data = {
            "status": "success",
            "data": [
                {"product": "笔记本电脑", "sales": 125000, "quantity": 25},
                {"product": "手机", "sales": 280000, "quantity": 140},
                {"product": "平板电脑", "sales": 95000, "quantity": 38},
                {"product": "智能手表", "sales": 68000, "quantity": 85},
                {"product": "耳机", "sales": 42000, "quantity": 210},
            ],
            "summary": "成功收集了5个产品类别的销售数据，总销售额: 610,000元",
        }

        import json
        result = json.dumps(mock_data, ensure_ascii=False, indent=2)
        
        return ActionOutput(
            is_exe_success=True,
            content=result,
            view=f"✅ 数据收集完成\n\n{result}",
        )


# ==================== 2. 定义数据分析 Action ====================
class DataAnalysisAction(Action):
    """数据分析动作"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._ai_out_schema = """
        请分析数据并按照以下格式返回：
        ```json
        {
            "status": "success/failed",
            "analysis": {
                "top_product": "销量最高的产品",
                "total_revenue": "总销售额",
                "avg_price": "平均单价",
                "insights": ["洞察1", "洞察2", ...]
            },
            "summary": "分析总结"
        }
        ```
        """

    @property
    def ai_out_schema(self) -> str:
        return self._ai_out_schema

    async def run(
        self,
        ai_message: str,
        resource: Optional[object] = None,
        rely_action_out: Optional[ActionOutput] = None,
        **kwargs,
    ) -> ActionOutput:
        """执行数据分析"""
        print(f"\n[DataAnalysisAction] 正在执行数据分析...")
        
        # 从依赖的 action 获取数据
        import json
        if rely_action_out and rely_action_out.content:
            data = json.loads(rely_action_out.content)
        else:
            return ActionOutput(
                is_exe_success=False,
                content="缺少数据源",
            )

        # 执行分析
        products = data.get("data", [])
        total_revenue = sum(p["sales"] for p in products)
        total_quantity = sum(p["quantity"] for p in products)
        avg_price = total_revenue / total_quantity if total_quantity > 0 else 0
        
        # 找出销量最高的产品
        top_product = max(products, key=lambda x: x["sales"])
        
        analysis_result = {
            "status": "success",
            "analysis": {
                "top_product": top_product["product"],
                "top_product_sales": top_product["sales"],
                "total_revenue": total_revenue,
                "total_quantity": total_quantity,
                "avg_price": round(avg_price, 2),
                "insights": [
                    f"{top_product['product']} 是销售额最高的产品",
                    f"平均单价为 {round(avg_price, 2)} 元",
                    f"总共售出 {total_quantity} 件商品",
                    "手机和笔记本电脑占据了主要销售额"
                ]
            },
            "summary": f"分析完成：总销售额 {total_revenue} 元，最畅销产品：{top_product['product']}"
        }

        result = json.dumps(analysis_result, ensure_ascii=False, indent=2)
        
        return ActionOutput(
            is_exe_success=True,
            content=result,
            view=f"📊 数据分析完成\n\n{result}",
        )


# ==================== 3. 定义报告生成 Action ====================
class ReportGenerationAction(Action):
    """报告生成动作"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._ai_out_schema = """
        请生成一份专业的 Markdown 格式分析报告，包含：
        - 标题
        - 执行摘要
        - 数据概览
        - 详细分析
        - 关键洞察
        - 建议
        """

    @property
    def ai_out_schema(self) -> str:
        return self._ai_out_schema

    async def run(
        self,
        ai_message: str,
        resource: Optional[object] = None,
        rely_action_out: Optional[ActionOutput] = None,
        **kwargs,
    ) -> ActionOutput:
        """生成分析报告"""
        print(f"\n[ReportGenerationAction] 正在生成报告...")
        
        import json
        if rely_action_out and rely_action_out.content:
            analysis = json.loads(rely_action_out.content)
        else:
            return ActionOutput(
                is_exe_success=False,
                content="缺少分析数据",
            )

        # 生成 Markdown 报告
        report = f"""# 电商销售数据分析报告

## 📋 执行摘要

本报告分析了电商平台的销售数据，涵盖5个主要产品类别。

## 📊 数据概览

- **总销售额**: {analysis['analysis']['total_revenue']:,} 元
- **总销售量**: {analysis['analysis']['total_quantity']} 件
- **平均单价**: {analysis['analysis']['avg_price']} 元
- **最畅销产品**: {analysis['analysis']['top_product']}

## 🔍 详细分析

### 销售额排名

1. **{analysis['analysis']['top_product']}**: {analysis['analysis']['top_product_sales']:,} 元

### 关键发现

{chr(10).join(f"- {insight}" for insight in analysis['analysis']['insights'])}

## 💡 关键洞察

1. **产品表现**: {analysis['analysis']['top_product']} 表现最佳，贡献了最大销售额
2. **价格策略**: 平均单价 {analysis['analysis']['avg_price']} 元，处于中等价位
3. **市场趋势**: 电子产品需求强劲，特别是手机和电脑类别

## 🎯 建议

1. **库存管理**: 增加 {analysis['analysis']['top_product']} 的库存
2. **营销策略**: 针对畅销产品加大推广力度
3. **产品组合**: 考虑推出配件和套餐优惠
4. **价格优化**: 对销量较低的产品考虑促销活动

## 📅 报告日期

{import_datetime_now()}

---
*本报告由 DB-GPT Multi-Agents 系统自动生成*
"""
        
        return ActionOutput(
            is_exe_success=True,
            content=report,
            view=f"📝 报告生成完成\n\n{report}",
        )


def import_datetime_now():
    """获取当前时间"""
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ==================== 4. 定义专业 Agents ====================
class DataCollectorAgent(ConversableAgent):
    """数据收集 Agent"""

    profile: ProfileConfig = ProfileConfig(
        name="DataCollector",
        role="DataCollector",
        goal="收集和整理销售数据",
        constraints=["确保数据完整性", "验证数据格式"],
        desc="专门负责从各个来源收集销售数据的 Agent",
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.actions = [DataCollectionAction()]


class DataAnalystAgent(ConversableAgent):
    """数据分析 Agent"""

    profile: ProfileConfig = ProfileConfig(
        name="DataAnalyst",
        role="DataAnalyst",
        goal="分析销售数据并提取洞察",
        constraints=["使用统计方法", "提供可操作的洞察"],
        desc="专门负责分析数据并提取商业洞察的 Agent",
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.actions = [DataAnalysisAction()]


class ReportWriterAgent(ConversableAgent):
    """报告撰写 Agent"""

    profile: ProfileConfig = ProfileConfig(
        name="ReportWriter",
        role="ReportWriter",
        goal="生成专业的分析报告",
        constraints=["使用清晰的语言", "包含可视化建议"],
        desc="专门负责将分析结果整理成专业报告的 Agent",
    )

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.actions = [ReportGenerationAction()]


# ==================== 5. 定义简单的管理器 ====================
class SimpleAnalysisManager(ManagerAgent):
    """简单的分析管理器"""

    profile: ProfileConfig = ProfileConfig(
        name="AnalysisManager",
        role="AnalysisManager",
        goal="协调数据收集、分析和报告生成流程",
        desc="管理整个数据分析工作流",
    )

    async def select_speaker(
        self,
        last_speaker: Agent,
        selector: Agent,
        now_goal_context: Optional[str] = None,
        pre_allocated: Optional[str] = None,
    ) -> Tuple[Agent, Optional[str]]:
        """选择下一个发言者（简单的顺序执行）"""
        # 简单的顺序: DataCollector -> DataAnalyst -> ReportWriter
        agent_order = ["DataCollector", "DataAnalyst", "ReportWriter"]
        
        if not hasattr(self, '_current_step'):
            self._current_step = 0
        
        if self._current_step < len(agent_order):
            agent_name = agent_order[self._current_step]
            self._current_step += 1
            return self.agent_by_name(agent_name), None
        else:
            # 所有步骤完成
            raise StopIteration("All agents have completed their tasks")

    async def act(
        self,
        message: AgentMessage,
        sender: Agent,
        reviewer: Optional[Agent] = None,
        **kwargs,
    ) -> ActionOutput:
        """执行管理动作"""
        self._current_step = 0
        results = []
        last_output = None

        try:
            # 顺序执行三个 Agent
            for agent in self.agents:
                print(f"\n{'='*60}")
                print(f"🤖 正在执行 Agent: {agent.name}")
                print(f"{'='*60}")
                
                # 创建消息
                if last_output:
                    # 传递上一个 Agent 的输出
                    agent_message = AgentMessage(
                        content=f"请基于以下数据完成你的任务：\n{last_output.content}",
                        rounds=message.rounds + 1,
                    )
                else:
                    agent_message = AgentMessage(
                        content=message.content,
                        rounds=message.rounds + 1,
                    )

                # 让 Agent 生成回复
                reply = await agent.generate_reply(
                    received_message=agent_message,
                    sender=self,
                    reviewer=reviewer,
                )

                if reply.action_report:
                    last_output = reply.action_report
                    results.append({
                        "agent": agent.name,
                        "result": last_output.content,
                    })
                
                if not reply.success:
                    return ActionOutput(
                        is_exe_success=False,
                        content=f"Agent {agent.name} 执行失败: {reply.content}",
                    )

            # 返回最终报告
            return ActionOutput(
                is_exe_success=True,
                content=last_output.content if last_output else "执行完成",
                view=last_output.view if last_output else "执行完成",
            )

        except Exception as e:
            return ActionOutput(
                is_exe_success=False,
                content=f"执行过程中发生错误: {str(e)}",
            )


# ==================== 6. 主函数 ====================
async def main():
    """主函数"""
    print("="*80)
    print("🚀 DB-GPT Multi-Agents 数据分析协作示例")
    print("="*80)
    
    # 初始化 LLM 客户端
    llm_client = None
    
    # 尝试使用不同的 LLM 服务
    if os.getenv("OPENAI_API_KEY"):
        from dbgpt.model.proxy.llms.chatgpt import OpenAILLMClient
        llm_client = OpenAILLMClient()
        print("✅ 使用 OpenAI LLM")
    elif os.getenv("SILICONFLOW_API_KEY"):
        from dbgpt.model.proxy.llms.siliconflow import SiliconFlowLLMClient
        llm_client = SiliconFlowLLMClient()
        print("✅ 使用 SiliconFlow LLM")
    else:
        print("⚠️  未检测到 LLM API Key，将使用模拟模式")
        print("   请设置以下环境变量之一：")
        print("   - OPENAI_API_KEY")
        print("   - SILICONFLOW_API_KEY")
        # 创建一个简单的模拟客户端
        from dbgpt.model.proxy.llms.chatgpt import OpenAILLMClient
        llm_client = OpenAILLMClient()

    # 创建上下文
    context = AgentContext(
        conv_id="data_analysis_demo_001",
        gpts_app_name="销售数据分析系统",
        max_new_tokens=2048,
    )

    # 创建共享内存
    agent_memory = AgentMemory()
    agent_memory.gpts_memory.init(conv_id="data_analysis_demo_001")

    try:
        print("\n📦 正在初始化 Agents...")
        
        # 1. 创建数据收集 Agent
        collector = (
            await DataCollectorAgent()
            .bind(context)
            .bind(LLMConfig(llm_client=llm_client))
            .bind(agent_memory)
            .build()
        )
        print("  ✓ DataCollectorAgent 初始化完成")

        # 2. 创建数据分析 Agent
        analyst = (
            await DataAnalystAgent()
            .bind(context)
            .bind(LLMConfig(llm_client=llm_client))
            .bind(agent_memory)
            .build()
        )
        print("  ✓ DataAnalystAgent 初始化完成")

        # 3. 创建报告撰写 Agent
        writer = (
            await ReportWriterAgent()
            .bind(context)
            .bind(LLMConfig(llm_client=llm_client))
            .bind(agent_memory)
            .build()
        )
        print("  ✓ ReportWriterAgent 初始化完成")

        # 4. 创建管理器并雇佣 Agents
        manager = (
            await SimpleAnalysisManager()
            .bind(context)
            .bind(agent_memory)
            .bind(LLMConfig(llm_client=llm_client))
            .build()
        )
        manager.hire([collector, analyst, writer])
        print("  ✓ AnalysisManager 初始化完成并雇佣了 3 个 Agent")

        # 5. 创建用户代理
        user_proxy = (
            await UserProxyAgent()
            .bind(context)
            .bind(agent_memory)
            .build()
        )
        print("  ✓ UserProxyAgent 初始化完成")

        print("\n" + "="*80)
        print("🎯 开始执行任务...")
        print("="*80)

        # 6. 发起对话
        await user_proxy.initiate_chat(
            recipient=manager,
            reviewer=user_proxy,
            message="请收集电商销售数据，进行分析，并生成一份专业的分析报告",
        )

        print("\n" + "="*80)
        print("✅ 任务执行完成！")
        print("="*80)
        
        print("\n📊 查看追踪日志:")
        print("   /tmp/multi_agents_data_analysis_trace.jsonl")

    except Exception as e:
        print(f"\n❌ 执行过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # 清理内存
        agent_memory.gpts_memory.clear(conv_id="data_analysis_demo_001")
        print("\n🧹 清理完成")


if __name__ == "__main__":
    """
    运行示例：
    
    1. 设置环境变量（选择其一）：
       export OPENAI_API_KEY=sk-xxx
       或
       export SILICONFLOW_API_KEY=sk-xxx
    
    2. 运行示例：
       python examples/agents/multi_agents_data_analysis_example.py
    
    3. 查看追踪日志：
       cat /tmp/multi_agents_data_analysis_trace.jsonl
    """
    asyncio.run(main())
