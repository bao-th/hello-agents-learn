import ast
import operator

import math
from typing import Dict, Any, List

from ..base import Tool


class CalculatorTool(Tool):
    """Python计算器工具"""

    # 支持的基本运算
    OPERATORS = {
        ast.Add: operator.add,  # +
        ast.Sub: operator.sub,  # -
        ast.Mult: operator.mul,  # *
        ast.Div: operator.truediv,  # /
        ast.Pow: operator.pow,  # **
        ast.BitXor: operator.xor,  # ^ 按位异或
        ast.USub: operator.neg,  # -x 一元负号（取负数）
    }

    # 支持的基本函数
    FUNCTIONS = {
        'abs': abs,  # 绝对值
        'round': round,  # 四舍五入
        'max': max,  # 最大值
        'min': min,  # 最小值
        'sum': sum,  # 求和
        'sqrt': math.sqrt,  # 开平方
        'sin': math.sin,  # 正弦
        'cos': math.cos,  # 余弦
        'tan': math.tan,  # 正切
        'log': math.log,  # 自然对数
        'exp': math.exp,  # 指数函数
        'pi': math.pi,  # 圆周率
        'e': math.e,  # 自然对数的底数
    }

    def __init__(self):
        super().__init__(
            name="python_calculator",
            description="执行数学计算。支持基本运算、数学函数等。例如：2+3*4, sqrt(16), sin(pi/2)等。"
        )

    def run(self, parameters: Dict[str, Any]) -> str:
        """
        执行计算

        Args:
            parameters: 包含input参数的字典

        Returns:
            计算结果
        """
        # 支持两种参数格式：input 和 expression
        expression = parameters.get('input', '') or parameters.get('expression', '')
        if not expression:
            return "错误：计算表达式不能为空"

        print(f"🧮 正在计算: {expression}")

        try:
            # 解析表达式
            node = ast.parse(expression, mode='eval')
            result = self._eval_node(node.body)
            result_str = str(result)
            print(f"✅ 计算结果: {result_str}")
            return result_str
        except Exception as e:
            error_msg = f"计算失败: {str(e)}"
            print(f"❌ {error_msg}")
            return error_msg

    def _eval_node(self, node):
        """递归计算AST节点"""
        if isinstance(node, ast.Constant):  # <number>
            return node.value
        elif isinstance(node, ast.Num):  # Python < 3.8
            return node.n
        elif isinstance(node, ast.BinOp):  # <left> <operator> <right>
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            op = self.OPERATORS[type(node.op)]
            return op(left, right)
        elif isinstance(node, ast.UnaryOp):
            return self.OPERATORS[type(node.op)](self._eval_node(node.operand))
        elif isinstance(node, ast.Call):
            func_name = node.func.id
            if func_name in self.FUNCTIONS:
                args = [self._eval_node(arg) for arg in node.args]
                return self.FUNCTIONS[func_name](*args)
            else:
                raise ValueError(f"不支持的函数: {func_name}")
        elif isinstance(node, ast.Name):
            if node.id in self.FUNCTIONS:
                return self.FUNCTIONS[node.id]
            else:
                raise ValueError(f"未定义的变量: {node.id}")
        else:
            raise ValueError(f"不支持的表达式类型: {type(node)}")

    def get_parameters(self):
        """获取工具参数定义"""
        from ..base import ToolParameter
        return [
            ToolParameter(
                name="input",
                type="string",
                description="要计算的数学表达式，支持基本运算和数学函数",
                required=True
            )
        ]


def calculate(expression: str) -> str:
    """
    执行数学计算

    Args:
        expression: 数学表达式

    Returns:
        计算结果字符串
    """
    tool = CalculatorTool()
    return tool.run({"input": expression})
