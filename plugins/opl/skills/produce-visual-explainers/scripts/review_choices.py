"""Format choices from *verified* CLI availability. No discovery or model calls."""

PROVIDERS = ("Codex", "Gemini", "Claude")


def peer_tier(current_rank: int, peer_tier_count: int) -> int:
    if current_rank < 1 or peer_tier_count < 1:
        raise ValueError("Tier ranks and counts start at one")
    return min(current_rank, peer_tier_count)


def choices(current: str, eligible: list[str]) -> list[str]:
    if current not in PROVIDERS or not set(eligible) <= set(PROVIDERS):
        raise ValueError("Supply verified provider names only")
    peers = [p for p in PROVIDERS if p != current and p in eligible]
    if not peers:
        return []
    if len(peers) == 1:
        return [f"1. (recommended) Add {peers[0]}.",
                "2. Continue with the current reviewer only."]
    a, b = peers
    return [f"1. (recommended) Use {a} and {b}.",
            f"2. Use {a} only.", f"3. Use {b} only.",
            "Or reply 'neither' to continue without another provider."]


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--current", required=True, choices=PROVIDERS)
    parser.add_argument("--eligible", nargs="*", choices=PROVIDERS, default=[])
    args = parser.parse_args()
    for line in choices(args.current, args.eligible):
        print(line)
