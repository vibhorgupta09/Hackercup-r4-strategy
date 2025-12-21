import sys
from collections import defaultdict

def solve():
    data = sys.stdin.read().strip().split()
    it = iter(data)

    T = int(next(it))
    out = []

    for tc in range(1, T + 1):
        N = int(next(it))
        M = int(next(it))
        A = int(next(it))
        B = int(next(it))

        reindeers = []  # (id, weight)
        rid = 1

        for i in range(N):
            for j in range(M + 1):
                w = int(next(it))
                if w != -1:
                    reindeers.append((rid, w))
                rid += 1

        # group by weight % M
        buckets = defaultdict(list)
        for r, w in reindeers:
            buckets[w % M].append((r, w))

        used = set()
        teams = []

        # greedily form mod-0 teams
        while True:
            team = []
            total = 0
            for mod in list(buckets.keys()):
                while buckets[mod] and len(team) < M:
                    r, w = buckets[mod].pop()
                    team.append(r)
                    total = (total + w) % M
                if len(team) == M:
                    break

            if len(team) < M:
                break

            if total == 0:
                teams.append(team)
            # otherwise discard team (baseline choice)

        K = len(teams)
        net = A * K  # no penalties since balance = 0

        out.append(f"Case #{tc}: {net} {K}")
        for t in teams:
            out.append(" ".join(map(str, t)))

    print("\n".join(out))


if __name__ == "__main__":
    solve()