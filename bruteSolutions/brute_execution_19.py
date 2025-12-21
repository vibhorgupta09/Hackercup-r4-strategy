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

        # Consume adjacency matrix lower triangle: (N-1) lines with 1..N-1 ints
        for i in range(1, N):
            for _ in range(i):
                next(it)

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
