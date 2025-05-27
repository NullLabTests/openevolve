"""
Main controller for OpenEvolve
"""

import asyncio
import logging
import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from openevolve.config import Config, load_config
from openevolve.database import Program, ProgramDatabase
from openevolve.evaluator.base import Evaluator
from openevolve.llm.ensemble import LLMEnsemble
from openevolve.prompt.sampler import PromptSampler
from openevolve.utils.code_utils import apply_diff, extract_diffs

logger = logging.getLogger(__name__)


class OpenEvolve:
    """Main controller for the OpenEvolve framework"""

    def __init__(
        self,
        config: Config,
        initial_program_path: Optional[str] = None,
        evaluation_file: Optional[str] = None,
        output_dir: str = "output",
    ):
        self.config = config
        self.initial_program_path = initial_program_path
        self.evaluation_file = evaluation_file
        self.output_dir = output_dir
        self.iteration = 0
        self.log_handlers = []

        self._setup_logging()
        self.llm_ensemble = LLMEnsemble(self.config.llm)
        self.database = ProgramDatabase(self.config)
        self.prompt_sampler = PromptSampler(self.config.prompt)
        self.evaluator: Optional[Evaluator] = None
        self._load_evaluator()
        self._load_initial_program()

    def _setup_logging(self) -> None:
        """Configure logging with proper handler management"""
        log_dir = self.config.log_dir or os.path.join(self.output_dir, "logs")
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(
            log_dir, f"openevolve_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        )
        file_handler = logging.FileHandler(log_file)
        stream_handler = logging.StreamHandler()
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
        file_handler.setFormatter(formatter)
        stream_handler.setFormatter(formatter)
        logger.setLevel(getattr(logging, self.config.log_level))
        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)
        self.log_handlers.extend([file_handler, stream_handler])
        logger.info(f"Logging to {log_file}")

    def _load_evaluator(self) -> None:
        """Load the evaluator from the provided path"""
        if self.evaluation_file:
            import importlib.util
            import sys

            spec = importlib.util.spec_from_file_location("evaluator", self.evaluation_file)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                sys.modules["evaluator"] = module
                spec.loader.exec_module(module)
                evaluator_class = getattr(module, "Evaluator", None)
                if evaluator_class is None:
                    raise ValueError(f"No Evaluator class found in {self.evaluation_file}")
                self.evaluator = evaluator_class()
                if not isinstance(self.evaluator, Evaluator):
                    raise ValueError("Evaluator must be an instance of Evaluator")
                logger.info(f"Loaded evaluator from {self.evaluation_file}")
            else:
                raise ValueError(f"Could not load evaluator from {self.evaluation_file}")

    def _load_initial_program(self) -> None:
        """Load the initial program if provided"""
        if self.initial_program_path and self.iteration == 0:
            programs = self.database.get_programs_by_iteration(0)
            if programs:
                logger.info(
                    "Database already contains programs at iteration 0, skipping initial program"
                )
                return

            with open(self.initial_program_path, "r") as f:
                code = f.read()
            program = Program(
                id="initial",
                code=code,
                language="python",
                metrics={},
                iteration_found=0,
            )
            self.database.add(program)
            logger.info(f"Loaded initial program from {self.initial_program_path}")

    async def run(self, iterations: Optional[int] = None) -> None:
        """Run the evolution process"""
        max_iterations = iterations or self.config.max_iterations
        logger.info(f"Starting evolution for {max_iterations} iterations")

        while self.iteration < max_iterations:
            logger.info(f"Iteration {self.iteration + 1}/{max_iterations}")
            await self._evolve_step()
            self.iteration += 1

            if self.iteration % self.config.checkpoint_interval == 0:
                self._save_checkpoint()

        self._save_checkpoint()
        logger.info("Evolution completed")
        self._cleanup_logging()

    async def _evolve_step(self) -> None:
        """Perform a single evolution step"""
        parent, inspirations = self.database.sample()
        prompt = self.prompt_sampler.build_prompt(
            current_program=parent.code,
            parent_program=parent.code,
            program_metrics=parent.metrics,
            previous_programs=[
                p.to_dict() for p in self.database.get_programs_by_iteration(self.iteration - 1)
            ],
            top_programs=[p.to_dict() for p in self.database.archive.values()],
        )

        response = await self.llm_ensemble.generate(prompt)
        new_code = response.get("code", parent.code)

        if self.config.diff_based_evolution:
            diffs = extract_diffs(response.get("diff", ""))
            if diffs:
                new_code = apply_diff(parent.code, response.get("diff", ""))

        new_program = Program(
            id=str(uuid.uuid4()),
            code=new_code,
            language=parent.language,
            metrics={},
            parent_id=parent.id,
            iteration_found=self.iteration,
            changes=response.get("diff", ""),
        )

        if self.evaluator:
            metrics = await self.evaluator.evaluate(new_program.code)
            new_program.metrics = metrics

        self.database.add(new_program)
        logger.debug(f"Added new program {new_program.id} with metrics {new_program.metrics}")

    def _save_checkpoint(self) -> None:
        """Save the current state to a checkpoint"""
        checkpoint_dir = os.path.join(self.output_dir, f"checkpoint_{self.iteration}")
        os.makedirs(checkpoint_dir, exist_ok=True)
        self.database.save_checkpoint(checkpoint_dir)
        logger.info(f"Saved checkpoint to {checkpoint_dir}")

    def load_checkpoint(self, checkpoint_dir: str) -> None:
        """Load state from a checkpoint"""
        self.database.load_checkpoint(checkpoint_dir)
        self.iteration = max(p.iteration_found for p in self.database.programs.values()) + 1
        logger.info(f"Loaded checkpoint from {checkpoint_dir}")

    def _cleanup_logging(self) -> None:
        """Close and remove logging handlers"""
        for handler in self.log_handlers:
            handler.close()
            logger.removeHandler(handler)
        self.log_handlers.clear()
