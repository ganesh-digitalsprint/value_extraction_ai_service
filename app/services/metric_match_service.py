from difflib import get_close_matches

def match_metric(target_metric: str, candidates: list[str]):
    matches = get_close_matches(
        target_metric.lower(),
        [c.lower() for c in candidates],
        n=1,
        cutoff=0.6
    )
    if matches:
        idx = [c.lower() for c in candidates].index(matches[0])
        return idx, candidates[idx]

    return None, None
