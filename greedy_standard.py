import heapq
from collections import defaultdict

# ========== GREEDY ALGORITHMS - STANDARD ==========

def print_step(step, message):
    """Print algorithm steps clearly"""
    print(f"Step {step}: {message}")

def print_separator():
    """Print separator line"""
    print("-" * 50)

# 1. FRACTIONAL KNAPSACK
def fractional_knapsack():
    print("\n=== FRACTIONAL KNAPSACK PROBLEM ===")
    print("Pack items into knapsack to maximize value")
    print("Can take fractional parts of items\n")
    
    n = int(input("Enter number of items: "))
    items = []
    
    print_step(1, "Enter item details (value and weight)")
    for i in range(n):
        print(f"\nItem {i+1}:")
        value = int(input("  Value: "))
        weight = int(input("  Weight: "))
        ratio = value / weight
        items.append((value, weight, ratio))
        print(f"  Value/Weight ratio: {ratio:.2f}")
    
    capacity = int(input("\nEnter knapsack capacity: "))
    
    print_step(2, "Sort items by value/weight ratio (descending)")
    items.sort(key=lambda x: x[2], reverse=True)
    for i, (v, w, r) in enumerate(items):
        print(f"  Item {i+1}: Value={v}, Weight={w}, Ratio={r:.2f}")
    
    print_step(3, "Pack items greedily by best ratio")
    total_value = 0
    remaining_capacity = capacity
    
    for value, weight, ratio in items:
        if remaining_capacity >= weight:
            remaining_capacity -= weight
            total_value += value
            print(f"  Took full item: value={value}, weight={weight}")
        else:
            fraction = remaining_capacity / weight
            total_value += value * fraction
            print(f"  Took {fraction:.2f} of item: value={value * fraction:.2f}")
            break
    
    print_separator()
    print(f"\nMaximum value achieved: {total_value:.2f}")
    print(f"Remaining capacity: {remaining_capacity}")

# 2. ACTIVITY SELECTION
def activity_selection():
    print("\n=== ACTIVITY SELECTION PROBLEM ===")
    print("Select maximum number of non-overlapping activities\n")
    
    n = int(input("Enter number of activities: "))
    activities = []
    
    print_step(1, "Enter activity details (start and finish times)")
    for i in range(n):
        print(f"\nActivity {i+1}:")
        start = int(input("  Start time: "))
        finish = int(input("  Finish time: "))
        activities.append((start, finish, i+1))
    
    print_step(2, "Sort activities by finish time")
    activities.sort(key=lambda x: x[1])
    for s, f, idx in activities:
        print(f"  Activity {idx}: Start={s}, Finish={f}")
    
    print_step(3, "Select activities greedily (earliest finish first)")
    selected = [activities[0]]
    last_finish = activities[0][1]
    print(f"  Selected Activity {activities[0][2]}: ({activities[0][0]}, {activities[0][1]})")
    
    for i in range(1, n):
        if activities[i][0] >= last_finish:
            selected.append(activities[i])
            last_finish = activities[i][1]
            print(f"  Selected Activity {activities[i][2]}: ({activities[i][0]}, {activities[i][1]})")
    
    print_separator()
    print(f"\nTotal activities selected: {len(selected)}")
    print("Selected activities:", [(s, f) for s, f, _ in selected])

# 3. EGYPTIAN FRACTION
def egyptian_fraction():
    print("\n=== EGYPTIAN FRACTION ===")
    print("Represent a fraction as sum of unit fractions\n")
    
    num = int(input("Enter numerator: "))
    den = int(input("Enter denominator: "))
    
    print_step(1, f"Convert {num}/{den} to Egyptian fraction")
    print(f"Result: ", end="")
    
    original_num, original_den = num, den
    fractions = []
    step = 2
    
    while num != 0:
        x = (den + num - 1) // num
        fractions.append(f"1/{x}")
        print(f"1/{x} ", end="")
        if num != original_num:
            print(f"+ ", end="")
        num = num * x - den
        den = den * x
    
    print("\n")
    print_separator()
    print(f"Egyptian Fraction: {' + '.join(fractions)}")

# 4. TRAVELING SALESMAN PROBLEM (TSP)
def traveling_salesman():
    print("\n=== TRAVELING SALESMAN PROBLEM (Greedy) ===")
    print("Find shortest path visiting all cities once\n")
    
    n = int(input("Enter number of cities: "))
    graph = []
    
    print_step(1, "Enter distance matrix (space-separated):")
    for i in range(n):
        row = list(map(int, input(f"Row {i}: ").split()))
        graph.append(row)
    
    print_step(2, "Start from city 0 and visit nearest unvisited city")
    
    visited = [False] * n
    visited[0] = True
    current = 0
    cost = 0
    path = [0]
    
    for step_num in range(n - 1):
        minimum = float('inf')
        next_city = -1
        
        for j in range(n):
            if not visited[j] and graph[current][j] < minimum:
                minimum = graph[current][j]
                next_city = j
        
        visited[next_city] = True
        cost += minimum
        current = next_city
        path.append(current)
        print(f"  Step {step_num + 1}: Visit city {current}, cost = {minimum}")
    
    cost += graph[current][0]
    path.append(0)
    print(f"  Return to city 0, cost = {graph[current][0]}")
    
    print_separator()
    print(f"\nPath: {' -> '.join(map(str, path))}")
    print(f"Total cost: {cost}")

# 5. JOB SEQUENCING WITH DEADLINES
def job_sequencing():
    print("\n=== JOB SEQUENCING WITH DEADLINES ===")
    print("Schedule jobs to maximize profit before deadlines\n")
    
    n = int(input("Enter number of jobs: "))
    jobs = []
    
    print_step(1, "Enter job details (ID, deadline, profit)")
    for i in range(n):
        print(f"\nJob {i+1}:")
        job_id = input("  Job ID: ")
        deadline = int(input("  Deadline: "))
        profit = int(input("  Profit: "))
        jobs.append((job_id, deadline, profit))
    
    print_step(2, "Sort jobs by profit (descending)")
    jobs.sort(key=lambda x: x[2], reverse=True)
    for job_id, deadline, profit in jobs:
        print(f"  Job {job_id}: Deadline={deadline}, Profit={profit}")
    
    print_step(3, "Schedule jobs (earliest deadline slot within deadline)")
    max_deadline = max(job[1] for job in jobs)
    slots = [None] * max_deadline
    total_profit = 0
    
    for job_id, deadline, profit in jobs:
        for slot in range(deadline - 1, -1, -1):
            if slots[slot] is None:
                slots[slot] = job_id
                total_profit += profit
                print(f"  Job {job_id} scheduled at slot {slot+1}")
                break
    
    print_separator()
    print(f"\nJob sequence: {[job for job in slots if job is not None]}")
    print(f"Total profit: {total_profit}")

# 6. HUFFMAN CODING
class Node:
    def __init__(self, freq, char, left=None, right=None):
        self.freq = freq
        self.char = char
        self.left = left
        self.right = right
    
    def __lt__(self, other):
        return self.freq < other.freq


def print_huffman_codes(node, code=""):
    """Print Huffman codes for each character"""
    if node is None:
        return
    
    if node.char is not None:
        print(f"  '{node.char}': {code}")
        return
    
    print_huffman_codes(node.left, code + "0")
    print_huffman_codes(node.right, code + "1")


def huffman_coding():
    print("\n=== HUFFMAN CODING ===")
    print("Create optimal prefix-free codes for characters\n")
    
    n = int(input("Enter number of characters: "))
    heap = []
    
    print_step(1, "Enter character frequencies")
    for i in range(n):
        char = input(f"Character {i+1}: ")
        freq = int(input(f"Frequency: "))
        heapq.heappush(heap, Node(freq, char))
        print(f"  Added '{char}' with frequency {freq}")
    
    print_step(2, "Build Huffman tree (combine lowest frequency nodes)")
    step_count = 1
    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)
        merged = Node(left.freq + right.freq, None, left, right)
        heapq.heappush(heap, merged)
        print(f"  Merge {step_count}: Combined nodes with freq {left.freq} and {right.freq}")
        step_count += 1
    
    root = heapq.heappop(heap)
    
    print_step(3, "Generate codes (0 for left, 1 for right)")
    print("\nHuffman Codes:")
    print_huffman_codes(root)

# ========== MAIN MENU ==========
def main():
    while True:
        print("\n" + "="*50)
        print("GREEDY ALGORITHMS - STANDARD")
        print("="*50)
        print("\n1. Fractional Knapsack")
        print("2. Activity Selection")
        print("3. Egyptian Fraction")
        print("4. Traveling Salesman Problem (TSP)")
        print("5. Job Sequencing with Deadlines")
        print("6. Huffman Coding")
        print("7. Exit")
        
        choice = input("\nEnter your choice (1-7): ")
        
        if choice == '1':
            fractional_knapsack()
        elif choice == '2':
            activity_selection()
        elif choice == '3':
            egyptian_fraction()
        elif choice == '4':
            traveling_salesman()
        elif choice == '5':
            job_sequencing()
        elif choice == '6':
            huffman_coding()
        elif choice == '7':
            print("\nGoodbye!")
            break
        else:
            print("Invalid choice! Please enter a number between 1-7")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
