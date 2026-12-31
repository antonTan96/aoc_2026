import os
import time

def get_area(p1,p2):
    return (1+abs(p1[0]-p2[0])) *(1+abs(p1[1]-p2[1])) 

def get_compressed(p):
    px,py = p
    compx,compy=0,0
    for low,high in compressed_x:
        if low<=px and px<=high:
            break
        compx += 1
    for low, high in compressed_y:
        if low <= py and py<=high:
            break
        compy += 1
    return (compx,compy)


file_path = os.path.join(os.path.dirname(__file__), 'input.in')
with open(file_path, 'r') as file:
    content = file.read()
coords = content.splitlines()
coords = [list(map(int, line.split(','))) for line in coords]

coords.sort()
last_x = 0
compressed_x = []
maxx = 0
maxy = 0
for cx, _ in coords:
    maxx = max(maxx,cx)
    if cx == last_x :
        continue
    if last_x  != cx - 1:
        compressed_x.append([last_x+1,cx-1])
    compressed_x.append([cx,cx])
    last_x = cx
coords.sort(key=lambda x: x[1])
last_y = 0
compressed_y = []
for _, cy in coords:
    maxy = max(maxy,cy)
    if cy == last_y :
        continue
    if last_y  != cy - 1:
        compressed_y.append([last_y+1,cy-1])
    compressed_y.append([cy,cy])
    last_y = cy
compressed_x.append([maxx + 1, maxx + 1])
compressed_y.append([maxy + 1, maxy + 1])
# recover original
with open(file_path, 'r') as file:
    content = file.read()
coords = content.splitlines()
coords = [list(map(int, line.split(','))) for line in coords]

borders = set()
for idx, (x,y) in enumerate(coords):
    x,y = get_compressed((x,y))

    basex,basey = get_compressed(coords[idx-1])
    if x == basex:
        for eachy in range(min(y,basey), max(y,basey)+1):
            borders.add((x,eachy))
    else:
        for eachx in range(min(x,basex), max(x,basex)+1):
            borders.add((eachx,y))
bad = set()
q = [[0,0]]
while q:
    x,y = q.pop(-1)
    if (x,y) in bad:
        continue
    bad.add((x,y))
    if x+1 < len(compressed_x) and (x+1,y) not in borders and (x+1,y) not in bad:
        q.append((x+1,y))
    if x-1 >= 0 and (x-1,y) not in borders and (x-1,y) not in bad:
        q.append((x-1,y))
    if y+1 < len(compressed_y) and (x,y+1) not in borders and (x,y+1) not in bad:
        q.append((x,y+1))
    if y-1 >= 0 and (x,y-1) not in borders and (x,y-1) not in bad:
        q.append((x,y-1))

bf = []
for i in range(len(coords)):
    for j in range(i+1, len(coords)):
        bf.append([-get_area(coords[i], coords[j]), coords[i], coords[j]])
bf.sort()
ans = 0
for idx, (a, c1,c2) in enumerate(bf):
    compx1, compy1 = get_compressed(c1)
    compx2, compy2 = get_compressed(c2)
    flag = True
    for x in range(min(compx1, compx2), max(compx1, compx2) + 1):
        for y in range(min(compy1, compy2), max(compy1, compy2) + 1):
            if (x,y) in bad:
                flag = False
                break
        if not flag:
            break
    if flag:
        print(idx, a)
        break