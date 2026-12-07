def read_input(input_file):
    with open(input_file, 'r') as f:
        return [line.strip() for line in f if line.strip()]

def count_squares(grid):
    height = len(grid); count = 0

    for r in range(height):
        row = grid[r]
        cols = [c for c, ch in enumerate(row) if ch == '#']
        for i in range(len(cols)):
            c1 = cols[i]
            for j in range(i + 1, len(cols)):
                c2 = cols[j]
                r2 = r + (c2 - c1)
                if r2 >= height: break
                if grid[r2][c1] == '#' and grid[r2][c2] == '#': count += 1
    return count

def count_all_squares(grid):
    height = len(grid)
    trees = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == '#']
    tree_set = set(trees); count = 0

    for i in range(len(trees)):
        r1, c1 = trees[i]
        for j in range(i + 1, len(trees)):
            r2, c2 = trees[j]
            if c2 <= c1: continue
            dr = r2 - r1
            dc = c2 - c1
            if r2 + dc >= height or c1 - dr < 0: continue
            if (r2 + dc, c2 - dr) in tree_set and (r1 + dc, c1 - dr) in tree_set: count += 1

    return count

grid = read_input("input.txt")
ans_1 = count_squares(grid)
ans_2 = count_all_squares(grid)

with open("out1.txt", 'w') as f:
    f.write(f"{ans_1}\n{ans_2}")
