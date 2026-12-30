from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Operation[Request, Result]:
    operation: Callable[[Request], Result]

    def run(self, input_data: Request) -> Result:
        return self.operation(input_data)
