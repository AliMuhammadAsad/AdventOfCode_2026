def read_input(input_file):
    num_counts = {}
    with open(input_file, 'r') as f:
        for token in f.read().split():
            num = int(token)
            num_counts[num] = num_counts.get(num, 0) + 1
    return num_counts

num_counts = read_input('input.txt')
sorted_nums = sorted(num_counts, key=num_counts.get)

bottom_3 = sorted_nums[:3]
top_3 = sorted_nums[-3:]

prod_1 = top_3[0] * top_3[1] * top_3[2]
prod_2 = bottom_3[0] * bottom_3[1] * bottom_3[2]

with open('out1.txt', 'w') as f:
    f.write(f"{prod_1}\n{prod_2}\n")