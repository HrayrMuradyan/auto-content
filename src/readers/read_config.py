import yaml
import sys
from pathlib import Path

def load_config(config_path):
    config_path = Path(config_path)

    if not config_path.exists():
        print(f"❌ Config file not found: {config_path}")
        sys.exit(1)

    try:
        with config_path.open("r") as f:
            config = yaml.safe_load(f)
    except yaml.YAMLError as e:
        print(f"❌ Failed to parse YAML file: {e}")
        sys.exit(1)

    return config