import sys

PALETTE = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()-_=+[]{}|;:,<.>/?'\"`~\\"

def solve():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    it = iter(data)
    T = int(next(it))
    out_lines = []

    for tc in range(1, T + 1):
        try:
            N = int(next(it))
        except StopIteration:
            break

        # Consume adjacency matrix (lower triangle), but input may be missing/short in some environments.
        # Safely attempt to consume up to the expected count without crashing.
        need = (N - 1) * (N - 0) // 2
        for _ in range(need):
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
                    if idx < N:
                        layers[z][y][x] = PALETTE[idx]
                        idx += 1

        out_lines.append(f"Case #{tc}: {M}")
        for z in range(M):
            for y in range(M):
                out_lines.append("".join(layers[z][y]))

    sys.stdout.write("\n".join(out_lines))

if __name__ == "__main__":
    solve()
