def read_input(input_file):
    adj = {}
    with open(input_file, 'r') as f:
        for line in f:
            line = line.strip()
            if not line: continue
            left, right = line.split('-')
            u = int(left)
            if u not in adj: adj[u] = set()
            for tok in right.split(','):
                v = int(tok)
                if v not in adj: adj[v] = set()
                adj[u].add(v); adj[v].add(u)
    return adj

def build_grid(adj):
    if len(adj) == 1: return [[next(iter(adj))]]

    start = next(u for u, nbrs in adj.items() if len(nbrs) == 2)
    row0 = [start]
    curr = next(iter(adj[start]))
    while True:
        row0.append(curr)
        if len(adj[curr]) == 2: break
        curr = next(v for v in adj[curr] if v != row0[-2] and len(adj[v]) <= 3)

    grid = [row0]; used = set(row0); n = len(row0)
    for _ in range(n - 1):
        new_row = []
        for u in grid[-1]:
            nxt = next(v for v in adj[u] if v not in used)
            new_row.append(nxt)
            used.add(nxt)
        grid.append(new_row)

    return grid

def find_middle_light(adj):
    grid = build_grid(adj)
    mid = len(grid) // 2
    return grid[mid][mid]

def find_coordinates(adj, target_id, refs):
    grid = build_grid(adj)
    pos = {u: (r, c) for r, row in enumerate(grid) for c, u in enumerate(row)}

    id1, id2, id3 = list(refs.keys())
    r1, c1 = pos[id1]
    r2, c2 = pos[id2]
    r3, c3 = pos[id3]
    x1, y1 = refs[id1]
    x2, y2 = refs[id2]
    x3, y3 = refs[id3]

    dr2, dc2 = r2 - r1, c2 - c1
    dr3, dc3 = r3 - r1, c3 - c1
    det = dr2 * dc3 - dr3 * dc2

    rt, ct = pos[target_id]
    drt, dct = rt - r1, ct - c1
    num_a = drt * dc3 - dr3 * dct
    num_b = dr2 * dct - drt * dc2

    x = x1 + (num_a * (x2 - x1) + num_b * (x3 - x1)) // det
    y = y1 + (num_a * (y2 - y1) + num_b * (y3 - y1)) // det
    return f"{x},{y}"

adj = read_input('input.txt')
ans_1 = find_middle_light(adj)
ans_2 = find_coordinates(adj, 2026, {1: (47, 30), 2: (29, 59), 3: (56, 35)})

with open("out1.txt", 'w') as f: 
    f.write(f"{ans_1}\n{ans_2}")
