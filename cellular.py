#!/usr/bin/env python3
"""cellular - Cellular automata (1D elementary, Game of Life, custom rules)."""

import sys, time

def cmd_elementary(args):
    """Run 1D elementary cellular automaton (rules 0-255)."""
    rule = int(args[0]) if args else 110
    width = int(args[1]) if len(args) > 1 else 79
    steps = int(args[2]) if len(args) > 2 else 40
    ruleset = [(rule >> i) & 1 for i in range(8)]
    cells = [0] * width
    cells[width // 2] = 1
    for _ in range(steps):
        print(''.join('█' if c else ' ' for c in cells))
        new = [0] * width
        for i in range(width):
            l = cells[(i-1) % width]
            c = cells[i]
            r = cells[(i+1) % width]
            idx = (l << 2) | (c << 1) | r
            new[i] = ruleset[idx]
        cells = new

def cmd_life(args):
    """Run Conway's Game of Life."""
    width = 40; height = 20; steps = 50; delay = 0.1
    pattern = 'glider'
    i = 0
    while i < len(args):
        if args[i] in ('-w', '--width'): width = int(args[i+1]); i += 2
        elif args[i] in ('-h', '--height'): height = int(args[i+1]); i += 2
        elif args[i] in ('-n', '--steps'): steps = int(args[i+1]); i += 2
        elif args[i] in ('-d', '--delay'): delay = float(args[i+1]); i += 2
        else: pattern = args[i]; i += 1

    grid = set()
    cx, cy = width // 2, height // 2
    patterns = {
        'glider': [(0,0),(1,0),(2,0),(2,1),(1,2)],
        'blinker': [(0,0),(1,0),(2,0)],
        'block': [(0,0),(1,0),(0,1),(1,1)],
        'beacon': [(0,0),(1,0),(0,1),(3,2),(2,3),(3,3)],
        'rpentomino': [(1,0),(2,0),(0,1),(1,1),(1,2)],
        'glider_gun': [
            (24,0),(22,1),(24,1),(12,2),(13,2),(20,2),(21,2),(34,2),(35,2),
            (11,3),(15,3),(20,3),(21,3),(34,3),(35,3),(0,4),(1,4),(10,4),
            (16,4),(20,4),(21,4),(0,5),(1,5),(10,5),(14,5),(16,5),(17,5),
            (22,5),(24,5),(10,6),(16,6),(24,6),(11,7),(15,7),(12,8),(13,8),
        ],
    }
    if pattern in patterns:
        for dx, dy in patterns[pattern]:
            grid.add((cx+dx, cy+dy))
    else:
        # random
        import random
        for _ in range(width * height // 4):
            grid.add((random.randint(0, width-1), random.randint(0, height-1)))

    for step in range(steps):
        # render
        lines = []
        for y in range(height):
            lines.append(''.join('█' if (x,y) in grid else ' ' for x in range(width)))
        frame = f"Step {step} ({len(grid)} cells)\n" + '\n'.join(lines)
        sys.stdout.write(f"\033[H\033[2J{frame}\n")
        sys.stdout.flush()

        # evolve
        neighbors = {}
        for x, y in grid:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if dx == 0 and dy == 0: continue
                    nb = (x+dx, y+dy)
                    neighbors[nb] = neighbors.get(nb, 0) + 1
        new_grid = set()
        for cell, count in neighbors.items():
            if count == 3 or (count == 2 and cell in grid):
                new_grid.add(cell)
        grid = new_grid
        time.sleep(delay)

    print(f"\nFinal: {len(grid)} cells after {steps} steps")

def cmd_stats(args):
    """Run elementary CA and compute statistics."""
    rule = int(args[0]) if args else 110
    width = 200
    steps = 100
    ruleset = [(rule >> i) & 1 for i in range(8)]
    cells = [0] * width
    cells[width // 2] = 1
    densities = []
    for _ in range(steps):
        densities.append(sum(cells) / width)
        new = [0] * width
        for i in range(width):
            l = cells[(i-1) % width]
            c = cells[i]
            r = cells[(i+1) % width]
            new[i] = ruleset[(l << 2) | (c << 1) | r]
        cells = new
    avg = sum(densities) / len(densities)
    print(f"Rule {rule}")
    print(f"  Avg density: {avg:.3f}")
    print(f"  Final density: {densities[-1]:.3f}")
    print(f"  Class: ", end='')
    if avg == 0 or densities[-1] == 0: print("I (dies)")
    elif abs(densities[-1] - densities[-2]) < 0.001 and len(set(densities[-10:])) <= 2: print("II (periodic)")
    elif rule in (30, 45, 73, 89, 101, 105, 150): print("III (chaotic)")
    elif rule in (54, 110, 124): print("IV (complex)")
    else: print("II/III (unknown)")

CMDS = {
    'elementary': (cmd_elementary, '[RULE] [WIDTH] [STEPS] — 1D automaton (rules 0-255)'),
    'life': (cmd_life, '[PATTERN] [-n STEPS] — Conway\'s Game of Life'),
    'stats': (cmd_stats, '[RULE] — analyze elementary CA'),
}

def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print("Usage: cellular <command> [args...]")
        for n, (_, d) in sorted(CMDS.items()):
            print(f"  {n:12s} {d}")
        print("\nLife patterns: glider, blinker, block, beacon, rpentomino, glider_gun, random")
        sys.exit(0)
    cmd = sys.argv[1]
    if cmd not in CMDS: print(f"Unknown: {cmd}", file=sys.stderr); sys.exit(1)
    CMDS[cmd][0](sys.argv[2:])

if __name__ == '__main__':
    main()
