import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.indexing.index_builder import build_indexes


def main():
    parser = argparse.ArgumentParser(description="Build BM25 and embedding indexes.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=None,
        help="Path to data directory (defaults to settings.index_data_dir)",
    )
    args = parser.parse_args()
    build_indexes(args.data_dir)


if __name__ == "__main__":
    main()
