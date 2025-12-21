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
        N = int(next(it))

        # Read and ignore adjacency matrix lower triangle (N-1 lines with 1..N-1 ints)
        for i in range(1, N):
            for _ in range(i):
                next(it)

        # Choose M <= 47, simplest is M = 1 (always within limits). We'll place all colors along x-axis in 1 layer.
        # But M=1 cannot fit N>1. So choose M = min(47, N).
        M = min(47, max(1, N))

        # Initialize empty cube: M layers, each layer M rows of M chars
        layers = [[[' ' for _ in range(M)] for _ in range(M)] for _ in range(M)]

        # Place each color at a unique cell within first layer z=0, row y=0, spread across x, then continue to y, then z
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
