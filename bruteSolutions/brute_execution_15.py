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

        need = N * (N - 1) // 2
        for _ in range(need):
            try:
                next(it)
            except StopIteration:
                break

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
                line = "".join(layers[z][y])
                if len(line) < M:
                    line += " " * (M - len(line))
                out_lines.append(line)

    sys.stdout.write("\n".join(out_lines))

if __name__ == "__main__":
    solve()
