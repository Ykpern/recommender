import argparse
import json
import math
from collections import Counter
from pathlib import Path

def similarity(a, b):
    a, b = (Counter(a), Counter(b))
    dot = sum((n * b[k] for k, n in a.items()))
    norm = math.sqrt(sum((n * n for n in a.values())) * sum((n * n for n in b.values())))
    return dot / norm if norm else 0

def recommend(items, interests, limit=5):
    scores = [{'title': item['title'], 'score': round(similarity(item['tags'], interests), 4)} for item in items]
    return sorted(scores, key=lambda x: (-x['score'], x['title']))[:limit]
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('catalog', type=Path)
    p.add_argument('interests', nargs='+')
    p.add_argument('--limit', type=int, default=5)
    a = p.parse_args()
    print(json.dumps(recommend(json.loads(a.catalog.read_text()), a.interests, a.limit), indent=2))
