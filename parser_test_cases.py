# Top-level comment and import
import os

MY_GLOBAL_VAR = "hello"

# A simple function
def func_one(a, b):
    """My docstring."""
    # A comment inside a function
    return a + b

class MyClass:
    """A test class."""
    def __init__(self, x):
        self.x = x

    def method_one(self):
        # A comment inside a method
        return self.x * 2

async def async_func():
    """An async function."""
    pass

# Some more top-level code
if __name__ == "__main__":
    print("Hello from test cases")
