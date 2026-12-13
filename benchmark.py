"""Small repeatable benchmark: run questions through the cache and export summary."""
import json
from pathlib import Path
from src.semantic_cache import SemanticCache

def main():
    questions = json.loads(Path("data/test_questions.json").read_text(encoding="utf-8"))
    cache = SemanticCache()
    for item in questions:
        result = cache.ask(item["question"])
        print(
            f'{ "HIT" if result["cache_hit"] else "MISS":4} '
            f'{result["latency_ms"]:8.1f} ms | {item["question"]}'
        )
    print("\nSummary:")
    print(json.dumps(cache.metrics.summary(), indent=2))

if __name__ == "__main__":
    main()
