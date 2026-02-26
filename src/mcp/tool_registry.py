from typing import Callable, Dict, Any, List

class ToolRegistry:
    def __init__(self):
        self.tools = []

    def register_tool(self, name: str, description: str, input_model: Any, output_model: Any = None):
        """
        Decorator to register a function as an MCP tool.
        """
        def decorator(func: Callable):
            self.tools.append({
                "name": name,
                "description": description,
                "func": func,
                "input_model": input_model,
                "output_model": output_model
            })
            return func
        return decorator

    def get_tools(self) -> List[Dict[str, Any]]:
        return self.tools

# Global registry instance
registry = ToolRegistry()
