def read_input(input_file):
    with open(input_file, 'r') as f:
        return [tok[1:-1] for tok in f.read().split()]

def press_button(val, btn):
    if btn == 'oct': return int(format(val, 'o'))
    if btn == 'bksp': return val // 10
    if btn.startswith('*'): return val * int(btn[1:])
    if btn.startswith('/'): return val // int(btn[1:])
    if '->' in btn:
        a, b = btn.split('->')
        return int(str(val).replace(a, b))
    if val == 0: return int(btn)
    return int(str(val) + btn)

def sum_reachable(buttons, max_presses=None, max_val=None):
    reachable = {0}; frontier = {0}; steps = 0
    while frontier and (max_presses is None or steps < max_presses):
        next_frontier = set()
        for val in frontier:
            for btn in buttons:
                nxt = press_button(val, btn)
                if max_val is not None and nxt > max_val: continue
                if nxt not in reachable:
                    reachable.add(nxt)
                    next_frontier.add(nxt)
        frontier = next_frontier
        steps += 1
    return sum(reachable)

buttons = read_input('input.txt')
ans_1 = sum_reachable(buttons, max_presses=3)
ans_2 = sum_reachable(buttons, max_val=9999)

with open("out1.txt", 'w') as f:
    f.write(f"{ans_1}\n{ans_2}")
