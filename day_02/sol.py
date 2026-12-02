colors = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}

def read_input(input_file):
    with open(input_file, 'r') as f: return f.read().strip()

def total_distance(program):
    pos = 0; dist = 0
    for ch in program:
        target = colors[ch]
        step = (target - pos) % 6
        if step == 0:step = 6
        dist += step
        pos = target
    return dist

def rearranged_distance(program):
    counts = [0] * 6
    for ch in program:
        counts[colors[ch]] += 1

    pos = 0; dist = 0
    while any(counts):
        for step in (6, 5, 4, 3, 2, 1):
            target = (pos + step) % 6
            if counts[target] > 0:
                dist += step + 6 * (counts[target] - 1)
                counts[target] = 0
                pos = target
                break
    return dist

program = read_input("input.txt")
tot_distance = total_distance(program)
rearr_distance = rearranged_distance(program)

with open("out1.txt", 'w') as f:
    f.write(f"{tot_distance}\n{rearr_distance}")
