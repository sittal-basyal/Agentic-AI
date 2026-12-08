from langchain.tools import tool

@tool
def calculator(
    first_num: float,
    second_num: float,
    operation: str
) -> str:
    """Perform basic arithmetic: add, sub, mul, div."""

    try:

        if operation == "add":
            result = first_num + second_num

        elif operation == "sub":
            result = first_num - second_num

        elif operation == "mul":
            result = first_num * second_num

        elif operation == "div":

            if second_num == 0:
                return "Error: Division by zero is not allowed."

            result = first_num / second_num

        else:
            return "Unsupported operation."

        return str(result)

    except Exception as error:
        return f"Calculator error: {error}"
