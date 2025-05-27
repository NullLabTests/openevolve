"""
Configuration for OpenEvolve
"""

from typing import Any, Dict, List, Optional
import yaml


class PromptConfig:
    """Configuration for prompt generation"""

    def __init__(self, config_dict: Dict[str, Any] = None):
        self.system_message = "You are an expert software developer."
        self.num_top_programs = 3
        self.use_template_stochasticity = False
        self.template_variations: Dict[str, List[str]] = {}
        self.template_dir: Optional[str] = None

        if config_dict:
            self.from_dict(config_dict)

    def from_dict(self, config_dict: Dict[str, Any]) -> None:
        """Load config from dictionary"""
        self.system_message = config_dict.get("system_message", self.system_message)
        self.num_top_programs = config_dict.get("num_top_programs", self.num_top_programs)
        self.use_template_stochasticity = config_dict.get(
            "use_template_stochasticity", self.use_template_stochasticity
        )
        self.template_variations = config_dict.get("template_variations", self.template_variations)
        self.template_dir = config_dict.get("template_dir", self.template_dir)


class LLMConfig:
    """Configuration for LLM interaction"""

    def __init__(self, config_dict: Dict[str, Any] = None):
        self.primary_model = "gpt-3.5-turbo"
        self.primary_model_weight = 1.0
        self.secondary_model: Optional[str] = None
        self.secondary_model_weight = 0.0
        self.api_base = "https://api.openai.com/v1"
        self.api_key: Optional[str] = None  # API key for LLM provider
        self.temperature = 0.7
        self.top_p = 1.0
        self.max_tokens = 4096
        self.timeout = 300

        if config_dict:
            self.from_dict(config_dict)

    def from_dict(self, config_dict: Dict[str, Any]) -> None:
        """Load config from dictionary"""
        self.primary_model = config_dict.get("primary_model", self.primary_model)
        self.primary_model_weight = config_dict.get(
            "primary_model_weight", self.primary_model_weight
        )
        self.secondary_model = config_dict.get("secondary_model", self.secondary_model)
        self.secondary_model_weight = config_dict.get(
            "secondary_model_weight", self.secondary_model_weight
        )
        self.api_base = config_dict.get("api_base", self.api_base)
        self.api_key = config_dict.get("api_key", self.api_key)
        self.temperature = config_dict.get("temperature", self.temperature)
        self.top_p = config_dict.get("top_p", self.top_p)
        self.max_tokens = config_dict.get("max_tokens", self.max_tokens)
        self.timeout = config_dict.get("timeout", self.timeout)


class EvaluatorConfig:
    """Configuration for program evaluation"""

    def __init__(self, config_dict: Dict[str, Any] = None):
        self.timeout = 30
        self.cascade_evaluation = False
        self.cascade_thresholds: List[float] = []
        self.parallel_evaluations = 1
        self.use_llm_feedback = False

        if config_dict:
            self.from_dict(config_dict)

    def from_dict(self, config_dict: Dict[str, Any]) -> None:
        """Load config from dictionary"""
        self.timeout = config_dict.get("timeout", self.timeout)
        self.cascade_evaluation = config_dict.get("cascade_evaluation", self.cascade_evaluation)
        self.cascade_thresholds = config_dict.get("cascade_thresholds", self.cascade_thresholds)
        self.parallel_evaluations = config_dict.get(
            "parallel_evaluations", self.parallel_evaluations
        )
        self.use_llm_feedback = config_dict.get("use_llm_feedback", self.use_llm_feedback)


class DatabaseConfig:
    """Configuration for program database"""

    def __init__(self, config_dict: Dict[str, Any] = None):
        self.population_size = 50
        self.archive_size = 20
        self.num_islands = 1
        self.elite_selection_ratio = 0.2
        self.exploitation_ratio = 0.5
        self.mutation_rate = 0.1  # Default mutation rate
        self.in_memory = False

        if config_dict:
            self.from_dict(config_dict)

    def from_dict(self, config_dict: Dict[str, Any]) -> None:
        self.population_size = config_dict.get("population_size", self.population_size)
        self.archive_size = config_dict.get("archive_size", self.archive_size)
        self.num_islands = config_dict.get("num_islands", self.num_islands)
        self.elite_selection_ratio = config_dict.get(
            "elite_selection_ratio", self.elite_selection_ratio
        )
        self.exploitation_ratio = config_dict.get("exploitation_ratio", self.exploitation_ratio)
        self.mutation_rate = config_dict.get("mutation_rate", self.mutation_rate)
        self.in_memory = config_dict.get("in_memory", self.in_memory)


class Config:
    """Main configuration class"""

    def __init__(self, config_path: Optional[str] = None):
        self.max_iterations = 100
        self.checkpoint_interval = 10
        self.log_level = "INFO"
        self.log_dir: Optional[str] = None  # Default logging directory
        self.llm = LLMConfig()
        self.prompt = PromptConfig()
        self.evaluator = EvaluatorConfig()
        self.database = DatabaseConfig()
        self.diff_based_evolution = True
        self.allow_full_rewrites = False

        if config_path:
            self.load_from_file(config_path)

    def load_from_file(self, config_path: str) -> None:
        """Load configuration from YAML file"""
        with open(config_path, "r") as f:
            config_dict = yaml.safe_load(f)

        self.max_iterations = config_dict.get("max_iterations", self.max_iterations)
        self.checkpoint_interval = config_dict.get("checkpoint_interval", self.checkpoint_interval)
        self.log_level = config_dict.get("log_level", self.log_level)
        self.log_dir = config_dict.get("log_dir", self.log_dir)
        self.diff_based_evolution = config_dict.get(
            "diff_based_evolution", self.diff_based_evolution
        )
        self.allow_full_rewrites = config_dict.get("allow_full_rewrites", self.allow_full_rewrites)

        if "llm" in config_dict:
            self.llm = LLMConfig(config_dict["llm"])
        if "prompt" in config_dict:
            self.prompt = PromptConfig(config_dict["prompt"])
        if "evaluator" in config_dict:
            self.evaluator = EvaluatorConfig(config_dict["evaluator"])
        if "database" in config_dict:
            self.database = DatabaseConfig(config_dict["database"])


def load_config(config_path: str) -> Config:
    """Load configuration from a YAML file and return a Config object"""
    return Config(config_path)
