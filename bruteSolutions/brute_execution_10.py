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

        # Consume lower-triangle adjacency matrix entries
        need = N * (N - 1) // 2
        for _ in range(need):
            try:
                next(it)
            except StopIteration:
                break

        M = min(47, max(1, N))

        # Build M layers of MxM chars; default fill with spaces
        layers = [[[' ' for _ in range(M)] for _ in range(M)] for _ in range(M)]
        idx = 0
        for z in range(M):
            for y in range(M):
                for x in range(M):
                    if idx < N:
                        layers[z][y][x] = PALETTE[idx]
                        idx += 1
                    else:
                        break
                if idx >= N:
                    break
            if idx >= N:
                break

        out_lines.append(f"Case #{tc}: {M}")
        # Must output exactly M^2 lines, each exactly M chars
        for z in range(M):
            for y in range(M):
                out_lines.append("".join(layers[z][y]))

    sys.stdout.write("\n".join(out_lines))
    if out_lines:
        sys.stdout.write("\n")

if __name__ == "__main__":
    solve()
