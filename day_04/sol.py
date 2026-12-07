def read_input(input_file):
    with open(input_file, 'r') as f:
        return [line.strip() for line in f if line.strip()]

def min_instructions(barcode):
    n = len(barcode)
    known = [(i, ch) for i, ch in enumerate(barcode) if ch != '?']
    for p in range(1, n + 1):
        seen = {}
        ok = True
        for i, ch in known:
            r = i % p
            prev = seen.get(r)
            if prev is None: seen[r] = ch
            elif prev != ch:
                ok = False
                break
        if ok: return p
    return n

def total_instructions(barcodes):
    return sum(min_instructions(b) for b in barcodes)

barcodes = read_input('input.txt')
ans_1 = total_instructions(barcodes)
ans_2 = min_instructions("".join(barcodes))

with open("out1.txt", 'w') as f:
    f.write(f"{ans_1}\n{ans_2}")
