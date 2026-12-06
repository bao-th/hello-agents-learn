from typing import Any, Callable, Optional

from .base import Tool


class ToolRegistry:
    """
    HelloAgents工具注册表

    提供工具的注册、管理和执行功能。
    支持两种工具注册方式：
    1. Tool对象注册（推荐）
    2. 函数直接注册（简便）
    """

    def __init__(self):
        self._tools: dict[str, Tool] = {}
        self._functions: dict[str, dict[str, Any]] = {}

    def register_tool(self, tool: Tool):
        """注册Tool对象"""
        if tool.name in self._tools:
            print(f"⚠️ 警告:工具 '{tool.name}' 已存在，将被覆盖。")

        self._tools[tool.name] = tool
        print(f"✅ 工具 '{tool.name}' 已注册。")

    def register_function(self, name: str, description: str, func: Callable[[str], str]):
        """
        直接注册函数作为工具（简便方式）

        Args:
            name: 工具名称
            description: 工具描述
            func: 工具函数，接受字符串参数，返回字符串结果
        """
        if name in self._functions:
            print(f"⚠️ 警告:工具 '{name}' 已存在，将被覆盖。")

        self._functions[name] = {"description": description, "func": func}
        print(f"✅ 工具 '{name}' 已注册。")

    def get_tools_description(
        self,
        include_parameters: bool = False,
        max_params_per_tool: int = 5,
        max_param_desc_length: int = 60,
    ) -> str:
        """
        获取所有可用工具的格式化描述字符串

        Args:
            include_parameters: 是否附带参数定义。提示词路线（SimpleAgent/ReActAgent）
                建议开启，模型能直接看到参数名、类型和是否必填；原生 function calling
                已经通过 tools schema 下发完整参数，保持默认 False 可省 token。
            max_params_per_tool: 每个工具最多列出的参数个数，超出的部分用
                "……等 N 个参数"省略，避免大型 MCP 服务器把提示词撑爆。
            max_param_desc_length: 单个参数描述的最大长度，0 表示不截断。
        """
        descriptions = []

        # Tool对象描述
        for tool in self._tools.values():
            line = f"- {tool.name}: {tool.description}"
            if include_parameters:
                line += self._format_parameters(
                    tool, max_params_per_tool, max_param_desc_length
                )
            descriptions.append(line)

        # 函数工具描述
        for name, info in self._functions.items():
            descriptions.append(f"- {name}: {info['description']}")

        return "\n".join(descriptions) if descriptions else "暂无可用工具"

    def _format_parameters(
        self,
        tool: Tool,
        max_params: int,
        max_desc_length: int,
    ) -> str:
        """把工具参数格式化成一行提示词文本，无参数时返回空字符串"""
        try:
            params = tool.get_parameters()
        except Exception:
            return ""
        if not params:
            return ""

        # 参数过多时截断，避免提示词膨胀
        shown = params if max_params <= 0 else params[:max_params]

        items = []
        for param in shown:
            if param.required:
                flag = "必填"
            elif param.default is not None:
                flag = f"可选，默认 {param.default}"
            else:
                flag = "可选"

            # 截断过长的参数说明
            desc = param.description or ""
            if max_desc_length > 0 and len(desc) > max_desc_length:
                desc = desc[:max_desc_length] + "…"
            desc_part = f"；{desc}" if desc else ""

            items.append(f"{param.name} ({param.type}, {flag}{desc_part})")

        omitted = len(params) - len(shown)
        if omitted > 0:
            items.append(f"……等 {len(params)} 个参数")

        return "\n  参数：" + "; ".join(items)

    def execute_tool(self, name: str, input_text: str) -> str:
        """
        执行工具

        Args:
            name: 工具名称
            input_text: 输入参数

        Returns:
            工具执行结果
        """
        # 优先查找Tool对象
        if name in self._tools:
            tool = self._tools[name]
            try:
                # 简化参数传递，直接传入字符串
                return tool.run({"input": input_text})
            except Exception as e:
                return f"错误：执行工具 '{name}' 时发生异常: {str(e)}"

        # 查找函数工具
        elif name in self._functions:
            func = self._functions[name]["func"]
            try:
                return func(input_text)
            except Exception as e:
                return f"错误：执行工具 '{name}' 时发生异常: {str(e)}"

        else:
            return f"错误：未找到名为 '{name}' 的工具。"

    def get_tool(self, name: str) -> Optional[Tool]:
        """获取Tool对象"""
        return self._tools.get(name)

    def get_function(self, name: str) -> Optional[Callable]:
        """获取工具函数"""
        func_info = self._functions.get(name)
        return func_info["func"] if func_info else None

    def unregister(self, name: str):
        """注销工具"""
        if name in self._tools:
            del self._tools[name]
            print(f"🗑️ 工具 '{name}' 已注销。")
        elif name in self._functions:
            del self._functions[name]
            print(f"🗑️ 工具 '{name}' 已注销。")
        else:
            print(f"⚠️ 工具 '{name}' 不存在。")

    def list_tools(self) -> list[str]:
        """列出所有工具名称"""
        return list(self._tools.keys()) + list(self._functions.keys())

    def get_all_tools(self) -> list[Tool]:
        """获取所有Tool对象"""
        return list(self._tools.values())
