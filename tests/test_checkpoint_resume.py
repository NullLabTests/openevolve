import asyncio
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

from openevolve.config import Config
from openevolve.controller import OpenEvolve
from openevolve.database import Program


class TestCheckpointResume(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.initial_program_content = """def initial_program(): pass"""
        self.initial_program_path = os.path.join(self.test_dir, "initial_program.py")
        with open(self.initial_program_path, "w") as f:
            f.write(self.initial_program_content)
        self.evaluator_content = """\
from openevolve.evaluator.base import Evaluator

class Evaluator(Evaluator):
    async def evaluate(self, code: str) -> dict:
        return {"score": 0.5, "combined_score": 0.6}
"""
        self.evaluator_path = os.path.join(self.test_dir, "evaluator.py")
        with open(self.evaluator_path, "w") as f:
            f.write(self.evaluator_content)
        self.config = Config()
        self.config.database.in_memory = True

    def tearDown(self):
        """Clean up test environment"""
        import shutil

        shutil.rmtree(self.test_dir, ignore_errors=True)

    # ... (rest of the test methods remain unchanged)
