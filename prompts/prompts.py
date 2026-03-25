from pathlib import Path
from envyaml import EnvYAML


_current_dir = Path(__file__).parent.resolve()

llm_prompt = EnvYAML(f"{_current_dir}/llm_prompt.yaml")

