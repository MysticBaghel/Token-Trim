"""Contract for a calculation strategy.

A strategy owns the recommendation algorithm and the shape of the calculation
response. The API and frontend do not need to change when a new strategy is
added, as long as it implements these two methods.
"""

from typing import Protocol

from app.schemas.workload import Line, Workload


class LogicEngine(Protocol):
    name: str
    label: str

    def optimize_line(self, line: Line) -> dict: ...

    def optimize(self, workload: Workload) -> dict: ...
