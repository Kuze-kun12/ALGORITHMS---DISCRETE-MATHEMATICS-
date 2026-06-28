import heapq

# ===== GREEDY ALGORITHMS =====

def fractional_knapsack():
    n = int(input("Number of items: "))
    items = []

    for i in range(n):
        v = int(input("Value: "))
        w = int(input("Weight: "))
        items.append((v, w, v/w))

    cap = int(input("Knapsack capacity: "))

    items.sort(key=lambda x: x[2], reverse=True)

    total = 0
    for v, w, r in items:
        if cap >= w:
            cap -= w
            total += v
        else:
            total += v * (cap / w)
            break

    print("Maximum value:", total)


def activity_selection():
    n = int(input("Number of activities: "))
    acts = []

    for i in range(n):
        s = int(input("Start time: "))
        f = int(input("Finish time: "))
        acts.append((s, f))

    acts.sort(key=lambda x: x[1])

    result = [acts[0]]
    last = acts[0][1]

    for i in range(1, n):
        if acts[i][0] >= last:
            result.append(acts[i])
            last = acts[i][1]

    print("Selected activities:", result)


def egyptian_fraction():
    num = int(input("Numerator: "))
    den = int(input("Denominator: "))

    print("Egyptian Fraction:")
    while num != 0:
        x = (den + num - 1) // num
        print("1/" + str(x), end=" ")
        num = num * x - den
        den = den * x
    print()


def tsp():
    n = int(input("Number of cities: "))
    graph = []

    print("Enter distance matrix:")
    for i in range(n):
        graph.append(list(map(int, input().split())))

    visited = [False] * n
    visited[0] = True

    current = 0
    cost = 0

    print("Path: 0", end=" ")

    for i in range(n - 1):
        min_dist = 999999
        next_city = -1

        for j in range(n):
            if not visited[j] and graph[current][j] < min_dist:
                min_dist = graph[current][j]
                next_city = j

        visited[next_city] = True
        cost += min_dist
        current = next_city

        print("->", next_city, end=" ")

    cost += graph[current][0]

    print("-> 0")
    print("Total cost:", cost)


def job_sequencing():
    n = int(input("Number of jobs: "))
    jobs = []

    for i in range(n):
        jid = input("Job ID: ")
        d = int(input("Deadline: "))
        p = int(input("Profit: "))
        jobs.append((jid, d, p))

    jobs.sort(key=lambda x: x[2], reverse=True)

    max_deadline = max(jobs, key=lambda x: x[1])[1]
    slots = [None] * max_deadline

    profit = 0

    for j, d, p in jobs:
        for i in range(d - 1, -1, -1):
            if slots[i] is None:
                slots[i] = j
                profit += p
                break

    print("Job sequence:", slots)
    print("Total profit:", profit)


class Node:
    def __init__(self, f, c, l=None, r=None):
        self.f = f
        self.c = c
        self.l = l
        self.r = r

    def __lt__(self, other):
        return self.f < other.f


def print_codes(n, code=""):
    if n is None:
        return

    if n.c is not None:
        print(n.c, ":", code)

    print_codes(n.l, code + "0")
    print_codes(n.r, code + "1")


def huffman():
    n = int(input("Number of characters: "))
    heap = []

    for i in range(n):
        c = input("Character: ")
        f = int(input("Frequency: "))
        heapq.heappush(heap, Node(f, c))

    while len(heap) > 1:
        l = heapq.heappop(heap)
        r = heapq.heappop(heap)
        heapq.heappush(heap, Node(l.f + r.f, None, l, r))

    root = heapq.heappop(heap)

    print("Huffman Codes:")
    print_codes(root)


# ===== GRAPH ALGORITHMS =====

def kruskal():
    v = int(input("Vertices: "))
    e = int(input("Edges: "))
    edges = []

    for i in range(e):
        u = int(input("From: "))
        w = int(input("To: "))
        wt = int(input("Weight: "))
        edges.append((u, w, wt))

    parent = list(range(v))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    def union(a, b):
        parent[find(b)] = find(a)

    edges.sort(key=lambda x: x[2])
    cost = 0

    for u, v2, w in edges:
        if find(u) != find(v2):
            union(u, v2)
            cost += w
            print(u, "-", v2, ":", w)

    print("Total cost:", cost)


def prim():
    n = int(input("Vertices: "))
    graph = []

    print("Adjacency matrix:")
    for i in range(n):
        graph.append(list(map(int, input().split())))

    selected = [False] * n
    selected[0] = True

    edges = 0
    cost = 0

    while edges < n - 1:

        minimum = 999999
        x = y = 0

        for i in range(n):
            if selected[i]:
                for j in range(n):
                    if not selected[j] and graph[i][j]:
                        if graph[i][j] < minimum:
                            minimum = graph[i][j]
                            x = i
                            y = j

        print(x, "-", y, ":", graph[x][y])
        cost += graph[x][y]
        selected[y] = True
        edges += 1

    print("Total cost:", cost)


def dijkstra():
    n = int(input("Vertices: "))
    graph = []

    print("Adjacency matrix:")
    for i in range(n):
        graph.append(list(map(int, input().split())))

    s = int(input("Source vertex: "))

    dist = [999999] * n
    visited = [False] * n

    dist[s] = 0

    for i in range(n):

        min_dist = 999999
        u = -1

        for j in range(n):
            if not visited[j] and dist[j] < min_dist:
                min_dist = dist[j]
                u = j

        visited[u] = True

        for v in range(n):
            if graph[u][v] != 0 and not visited[v]:
                if dist[v] > dist[u] + graph[u][v]:
                    dist[v] = dist[u] + graph[u][v]

    print("Shortest distances:", dist)


def dial():
    v = int(input("Vertices: "))
    e = int(input("Edges: "))

    graph = [[] for _ in range(v)]
    max_w = 0

    for i in range(e):
        u = int(input("From: "))
        w = int(input("To: "))
        wt = int(input("Weight: "))

        graph[u].append((w, wt))

        if wt > max_w:
            max_w = wt

    source = int(input("Source: "))

    dist = [999999] * v
    dist[source] = 0

    bucket = [[] for _ in range(max_w * v + 1)]
    bucket[0].append(source)

    idx = 0

    while True:

        while idx < len(bucket) and len(bucket[idx]) == 0:
            idx += 1

        if idx == len(bucket):
            break

        u = bucket[idx].pop(0)

        for v2, w in graph[u]:

            if dist[v2] > dist[u] + w:

                dist[v2] = dist[u] + w
                bucket[dist[v2]].append(v2)

    print("Shortest distances:", dist)


# ===== MENU =====

while True:

    print("\n--- GREEDY ---")
    print("1 Fractional Knapsack")
    print("2 Activity Selection")
    print("3 Egyptian Fraction")
    print("4 Traveling Salesman")
    print("5 Job Sequencing")
    print("6 Huffman Coding")

    print("\n--- GRAPH ---")
    print("7 Kruskal")
    print("8 Prim")
    print("9 Dial")
    print("10 Dijkstra")

    print("q Quit")

    choice = input("Choice: ")

    if choice == "q":
        break

    elif choice == "1":
        fractional_knapsack()

    elif choice == "2":
        activity_selection()

    elif choice == "3":
        egyptian_fraction()

    elif choice == "4":
        tsp()

    elif choice == "5":
        job_sequencing()

    elif choice == "6":
        huffman()

    elif choice == "7":
        kruskal()

    elif choice == "8":
        prim()

    elif choice == "9":
        dial()

    elif choice == "10":
        dijkstra()