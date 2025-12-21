import sys

PALETTE = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()-_=+[]{}|;:,<.>/?'\"`~\\"

def solve():
    data = sys.stdin.read().split()
    if not data:
        return
    it = iter(data)
    T = int(next(it))
    out = []
    for tc in range(1, T + 1):
        try:
            N = int(next(it))
        except StopIteration:
            break

        # Read and ignore adjacency matrix lower triangle (N-1 lines with 1..N-1 ints)
        for i in range(1, N):
            for _ in range(i):
                try:
                    next(it)
                except StopIteration:
                    break

        M = min(47, max(1, N))

        layers = [[[' ' for _ in range(M)] for _ in range(M)] for _ in range(M)]

        idx = 0
        for z in range(M):
            for y in range(M):
                for x in range(M):
                    if idx >= N:
                        break
                    layers[z][y][x] = PALETTE[idx]
                    idx += 1
                if idx >= N:
                    break
            if idx >= N:
                break

        out.append(f"Case #{tc}: {M}")
        for z in range(M):
            for y in range(M):
                out.append("".join(layers[z][y]))
    sys.stdout.write("\n".join(out))

if __name__ == "__main__":
    solve()
