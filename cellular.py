#!/usr/bin/env python3
"""1D cellular automata."""
import sys
rule=int(sys.argv[1]) if len(sys.argv)>1 else 110
width=int(sys.argv[2]) if len(sys.argv)>2 else 79
steps=int(sys.argv[3]) if len(sys.argv)>3 else 40
cells=[0]*width; cells[width//2]=1
for _ in range(steps):
    print(''.join('█' if c else ' ' for c in cells))
    new=[0]*width
    for i in range(width):
        l=cells[(i-1)%width]; c=cells[i]; r=cells[(i+1)%width]
        idx=(l<<2)|(c<<1)|r
        new[i]=(rule>>idx)&1
    cells=new
print(f"\nRule {rule}, {width}x{steps}")
