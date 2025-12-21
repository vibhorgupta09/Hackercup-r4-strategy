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

        # Consume adjacency matrix lower triangle safely
        needed = N * (N - 1) // 2
        for _ in range(needed):
            try:
                next(it)
            except StopIteration:
                break

        M = 1
        while M < 47 and M * M * M < N:
            M += 1

        out_lines.append(f"Case #{tc}: {M}")

        idx = 0
        for _ in range(M * M):
            row = [' '] * M
            for x in range(M):
                if idx < N:
                    row[x] = PALETTE[idx]
                    idx += 1
            out_lines.append("".join(row))

    sys.stdout.write("\n".join(out_lines))

if __name__ == "__main__":
    solve()
