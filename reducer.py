import sys
current_key = None
current_total = 0

for line in sys.stdin:
    try:
        key, value = line.rstrip("\n").split("\t", 1)
        value = int(value)
    except ValueError:
        continue

    if current_key == key:
        current_total += value
    else:
        if current_key is not None:
            print(f"{current_key}\t{current_total}")
        current_key = key
        current_total = value

if current_key is not None:
    print(f"{current_key}\t{current_total}")
