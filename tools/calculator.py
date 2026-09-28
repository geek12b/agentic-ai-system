import ast
import operator

ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def evaluate_node(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numeric values are allowed.")

    if isinstance(node, ast.BinOp):
        operator_function = ALLOWED_OPERATORS.get(type(node.op))

        if operator_function is None:
            raise ValueError(
                f"Operator {type(node.op).__name__} is not allowed."
            )

        left = evaluate_node(node.left)
        right = evaluate_node(node.right)

        return operator_function(left, right)

    if isinstance(node, ast.UnaryOp):
        operator_function = ALLOWED_OPERATORS.get(type(node.op))

        if operator_function is None:
            raise ValueError(
                f"Operator {type(node.op).__name__} is not allowed."
            )

        operand = evaluate_node(node.operand)

        return operator_function(operand)

    raise ValueError(
        f"Expression element {type(node).__name__} is not allowed."
    )


def calculator(expression):
    try:
        tree = ast.parse(
            expression,
            mode="eval",
        )
        result = evaluate_node(tree.body)

        return str(result)

    except Exception as error:
        return f"Calculator error: {error}"
