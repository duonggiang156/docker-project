from pathlib import Path
from envyaml import EnvYAML

_current_dir = Path(__file__).parents[1]

def get_env():
    env = EnvYAML(f"{_current_dir}/env.yaml")
    return env

env = get_env()
