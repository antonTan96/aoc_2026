import os
file_path = os.path.join(os.path.dirname(__file__), 'input.in')
with open(file_path, 'r') as file:
    content = file.read()
lines = content.splitlines()
graph = {}
end_state = "out"
for line in lines:
    key, endpoints = line.split(':')
    graph[key] = endpoints.split() if endpoints else []
graph[end_state] = []
start = 'svr'
checkpoints = ['fft', 'dac']
q = []
def count_paths(start,finish):
    q = [finish]
    bad_states = set()
    # Count all paths from start to finish
    # if there is a path from start to X and a path from finish to X
    # X cannot exist in any path from start to finish in a DAG
    while q:
        cur = q.pop(-1)
        if cur not in graph:
            continue
        for node in graph[cur]:
            if node not in bad_states:
                q.append(node)
                bad_states.add(node)
    print("finished populating bad nodes:", len(bad_states), flush=True)
    q = [start]
    total = 0
    while q:
        cur = q.pop(-1)
        if cur == finish:
            total += 1
        if cur not in graph:
            continue
        for neighbor in graph[cur]:
            if neighbor not in bad_states:
                q.append(neighbor)
    return total
print (count_paths("svr", "fft") * count_paths("dac", "out") * count_paths("fft", "dac"))    



