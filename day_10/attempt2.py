    
import os
file_path = os.path.join(os.path.dirname(__file__), 'input.in')
with open(file_path, 'r') as file:
    content = file.read()
lines = content.splitlines()
lines= list(map(lambda x: x.split()[1:], lines))
total = 0
failed = 0
latestChoice = []
def ge(matrix):
    def colSub(col1,col2, multiple):
        for row in matrix:
            row[col2] -= row[col1] * multiple
    def colDivide(col, multiple):
        for row in matrix:
            row[col] /= multiple
    def colSwap(col1,col2):
        for row in matrix:
            row[col2], row[col1] = row[col1], row[col2]
    col = 0
    for i in range(len(matrix)-1):
        if col >= len(matrix[0]):
            break
        swapped = False
        for j in range(col,len(matrix[0])):
            if abs(matrix[i][j]) > 1e-9:
                colSwap(col,j)
                swapped = True
                break
        if not swapped:
            continue
        colDivide(col, matrix[i][col])
        for j in range(col+1,len(matrix[0])):
            colSub(col,j,matrix[i][j])
        col+=1
    return matrix

def backsub(matrix, choices,cur,maximum):
    global latestChoice
    ans = False
    pivot = len(choices)
    #find pivot algo
    #find col where all rows less than cur have col value of 0
    for i in range(len(matrix[0])-1,-1,-1):
        allZero = True
        for j in range(cur):
            if abs(matrix[j][i]) > 1e-7:
                allZero=False
                break
        if allZero and abs(matrix[cur][i]) > 1e-9:
            pivot = i
    if pivot == len(choices):
        for i in range(maximum+1):
            choices[cur] = i
            if backsub(matrix,choices,cur-1,maximum):
                return True
    else:
        choices[cur] = matrix[-1][pivot]
        for row in range(cur+1,len(matrix)-1):
            choices[cur] -= matrix[row][pivot] * choices[row]
        if choices[cur] >= -1e-9 and abs(round(choices[cur]) - choices[cur])<1e-9:
            if cur == 0:
                # print(choices)
                latestChoice = [round(c) for c in choices]
                ans = True
            else:
                ans = backsub(matrix,choices,cur-1,maximum)
        choices[cur] = 0
        
    return ans

total = 0
for idx, line in enumerate(lines):
    print(idx)
    target = list(map(lambda x: int(x), line[-1][1:-1].split(',')))
    buttons = []
    for eqn in line[:len(line)-1]:
        base = [0]* len(target)
        base.append(1)
        nums = list(map(lambda x: int(x), eqn[1:len(eqn)-1].split(',')))
        for num in nums:
            base[num] += 1
        buttons.append(base)
    presses = max(target)
    target.append(presses)
    # do magic
    buttons.append(target)
    safeguard = [[i for i in row] for row in buttons]
    flag = False
    for p in range(presses, presses * (len(safeguard))):
        buttons = [[i for i in row] for row in safeguard]
        buttons[-1][-1] = p
        buttons = ge(buttons)
        valid = True
        # scan for inconsistent eqns
        for col in range(len(buttons[0])):
            nonzero = False
            for row in range(len(buttons)-1):
                if abs(buttons[row][col]) >1e-9:
                    nonzero = True
                    break
            if not nonzero and abs(buttons[-1][col]) > 1e-9:
                valid = False
        if not valid:
            continue
        # count non zero columns
        choices = [0 for _ in buttons]
        choices.pop(-1)
        if backsub(buttons, choices, len(choices)-1, presses):
            if sum(latestChoice) != p:
                print(idx, " wrong sum:", p, "expected, actual:", sum(latestChoice))
            total += sum(latestChoice)
            # for row in buttons:
            #     print(row)
            # print(latestChoice)
            flag = True
            break
    print("__________")
print(total)
print(failed)
            

