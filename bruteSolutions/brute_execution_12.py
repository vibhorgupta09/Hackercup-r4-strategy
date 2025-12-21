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
        N = int(next(it))

        # Consume lower-triangle adjacency matrix entries (N-1 lines, i entries on i-th line)
        need = N * (N - 1) // 2
        for _ in range(need):
            next(it)

        # Need at least N cells; M^3 cells available. Keep M <= 47.
        M = 1
        while M < 47 and M * M * M < N:
            M += 1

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
