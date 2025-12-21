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

        # Consume adjacency matrix lower triangle: (N-1) lines with 1..N-1 ints
        for i in range(1, N):
            for _ in range(i):
                try:
                    next(it)
                except StopIteration:
                    break

        M = 1
        while M < 47 and M * M * M < N:
            M += 1

        out_lines.append(f"Case #{tc}: {M}")

        idx = 0
        total_lines = M * M
        for _ in range(total_lines):
            row = [' '] * M
            for x in range(M):
                if idx < N:
                    row[x] = PALETTE[idx]
                    idx += 1
            out_lines.append("".join(row))

    sys.stdout.write("\n".join(out_lines))

if __name__ == "__main__":
    solve()
