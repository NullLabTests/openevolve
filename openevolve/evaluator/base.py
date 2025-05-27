"""
Base evaluator class for OpenEvolve
"""

from abc import ABC, abstractmethod
from typing import Dict


class Evaluator(ABC):
    """Abstract base class for program evaluators"""

    @abstractmethod
    async def evaluate(self, code: str) -> Dict[str, float]:
        """Evaluate a program and return its metrics"""
        pass
