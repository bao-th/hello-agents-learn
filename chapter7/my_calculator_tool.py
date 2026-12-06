import ast
import operator

import math

from my_hello_agents.tools.registry import ToolRegistry


def my_calculate(expression: str) -> str:
    """简单的数学计算函数"""

    if not expression.strip():
        return "计算表达式不能为空"

    # 支持的基本运算
    operators = {
        ast.Add: operator.add,  # +
        ast.Sub: operator.sub,  # -
        ast.Mult: operator.mul,  # *
        ast.Div: operator.truediv,  # /
    }

    # 支持的基本函数
    functions = {
        'sqrt': math.sqrt,  # 开平方
        'pi': math.pi,  # 圆周率
    }

    try:
        node = ast.parse(expression, mode='eval')
        result = _eval_node(node.body, operators, functions)
        return str(result)
    except:
        return "计算失败，请检查表达式格式"


def _eval_node(node, operators, functions):
    """简化的表达式求值"""
    if isinstance(node, ast.Constant):  # <number>
        return node.value
    elif isinstance(node, ast.BinOp):  # <left> <operator> <right>
        left = _eval_node(node.left, operators, functions)
        right = _eval_node(node.right, operators, functions)
        op = operators.get(type(node.op))
        return op(left, right)
    elif isinstance(node, ast.Call):
        func_name = node.func.id
        if func_name in functions:
            args = [_eval_node(arg, operators, functions) for arg in node.args]
            return functions[func_name](*args)
        else:
            raise ValueError(f"不支持的函数: {func_name}")
    elif isinstance(node, ast.Name):
        if node.id in functions:
            return functions[node.id]
        else:
            raise ValueError(f"未定义的变量: {node.id}")
    else:
        raise ValueError(f"不支持的表达式类型: {type(node)}")


def create_calculator_registry():
    """创建包含计算器的工具注册表"""
    register = ToolRegistry()

    # 注册计算器函数
    register.register_function(
        name="my_calculator",
        description="简单的数学计算工具，支持基本运算(+,-,*,/)和sqrt函数",
        func=my_calculate
    )

    return register
