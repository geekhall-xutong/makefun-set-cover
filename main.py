import os
import sys
sys.setrecursionlimit(10000)

def solve_one(U, masks):
    full = (1 << U) - 1
    # dedupe, drop empty
    masks = list({m for m in masks if m})
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # drop dominated subsets (subset of another)
    masks.sort(key=lambda m: -m.bit_count())
    keep = []
    for m in masks:
        dominated = False
        for k in keep:
            if m | k == k:
                dominated = True
                break
        if not dominated:
            keep.append(m)
    masks = keep
    sizes = [m.bit_count() for m in masks]
    max_size = max(sizes)

    # greedy upper bound
    uncovered = full
    ub = 0
    while uncovered:
        best = max(masks, key=lambda m: (m & uncovered).bit_count())
        uncovered &= ~best
        ub += 1
    best_ans = [ub]

    # element -> masks covering it
    coverers = [[] for _ in range(U)]
    for m in masks:
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            coverers[e].append(m)
            mm ^= lsb

    def dfs(uncovered, chosen):
        if not uncovered:
            if chosen < best_ans[0]:
                best_ans[0] = chosen
            return
        # lower bound
        cnt = uncovered.bit_count()
        lb = (cnt + max_size - 1) // max_size
        if chosen + lb >= best_ans[0]:
            return
        # pick uncovered element with fewest coverers (that add something)
        mm = uncovered
        chosen_elem = -1
        chosen_opts = None
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            opts = [m for m in coverers[e] if m & uncovered]
            if chosen_opts is None or len(opts) < len(chosen_opts):
                chosen_elem = e
                chosen_opts = opts
                if len(opts) <= 1:
                    break
            mm ^= lsb
        # try options covering the most first
        chosen_opts.sort(key=lambda m: -(m & uncovered).bit_count())
        for m in chosen_opts:
            dfs(uncovered & ~m, chosen + 1)

    dfs(full, 0)
    return best_ans[0]

def solve_batch(data):
    if not data:
        return ""
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            U = next(it); M = next(it)
        except StopIteration:
            break
        masks = []
        for _ in range(M):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            masks.append(mask)
        out.append(str(solve_one(U, masks)))
    return "\n".join(out)

def main():
    # make.fun scoring: read /input/<id>.in, write /output/<id>.out
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as f:
                data = list(map(int, f.read().split()))
            result = solve_batch(data)
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
                f.write(result + ("\n" if result else ""))
        return
    data = list(map(int, sys.stdin.buffer.read().split()))
    sys.stdout.write(solve_batch(data))

if __name__ == "__main__":
    main()
