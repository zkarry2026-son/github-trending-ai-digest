"""v0.2-compatible project entrypoint using the installable skill's engine."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'skills' / 'github-trending-digest' / 'scripts'))
import trending_digest as engine

if __name__ == '__main__':
    engine.cli(ROOT)
