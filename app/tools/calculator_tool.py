"""
Calculator Tool
===============
Performs mathematical calculations.
Gemini uses this when it detects math in the user's question.
"""

from app.tools.base_tool import BaseTool


class CalculatorTool(BaseTool):
    """
    A calculator tool that evaluates mathematical expressions.
    
    Example:
        User: "What is 15 * 23?"
        Gemini calls: calculator(expression="15 * 23")
        Returns: "345"
    """
    
    @property
    def name(self) -> str:
        return "calculator"
    
    @property
    def description(self) -> str:
        return (
            "Evaluate a mathematical expression. "
            "Use this when the user asks for calculations, math problems, or numeric operations. "
            "Examples: 'What is 15 * 23?', 'Calculate 100 / 4', 'Square root of 144'"
        )
    
    def execute(self, expression: str) -> str:
        """
        Evaluate a math expression safely.
        
        Args:
            expression: A math expression like "15 * 23 + 7"
            
        Returns:
            The calculated result as a string.
        """
        try:
            # Safe evaluation — only allow basic math operators
            allowed_chars = set("0123456789+-*/().^ %")
            if not all(c in allowed_chars for c in expression.replace(" ", "")):
                return "Error: Invalid characters in expression. Only numbers and + - * / . ^ ( ) are allowed."
            
            # Replace ^ with ** for exponentiation
            expression = expression.replace("^", "**")
            
            # Evaluate safely
            result = eval(expression, {"__builtins__": {}}, {})
            
            return f"Result: {result}"
            
        except Exception as e:
            return f"Error calculating '{expression}': {str(e)}"


# Create instance
calculator_tool = CalculatorTool()