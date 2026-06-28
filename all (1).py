import sys
import time
import math
import os
import heapq


# ═════════════════════════════════════════════════════════════════
# COLOR DEFINITIONS (Simple, not OOP)
# ═════════════════════════════════════════════════════════════════
HEADER = '\033[95m'
BLUE = '\033[94m'
GREEN = '\033[92m'
YELLOW = '\033[93m'
FAIL = '\033[91m'
CYAN = '\033[96m'
ENDC = '\033[0m'
BOLD = '\033[1m'

# ═════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ═════════════════════════════════════════════════════════════════

def typewriter(text, speed=0.01, color=ENDC):
    """Print text with typewriter effect"""
    sys.stdout.write(color)
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(speed)
    print(ENDC)

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_note(title, logic):
    """Print a strategy note"""
    print(f"\n{BOLD}{HEADER}--- STRATEGY NOTE: {title} ---{ENDC}")
    typewriter(f"{YELLOW}{logic}{ENDC}", 0.005)
    print("-" * 40)

# ═════════════════════════════════════════════════════════════════
# GRAPH HELPER FUNCTIONS
# ═════════════════════════════════════════════════════════════════

def get_graph_input():
    """Read weighted graph input"""
    V = int(input("Number of vertices (nodes): "))
    if V < 2:
        raise ValueError("Need at least 2 vertices.")
    E = int(input("Number of edges: "))
    if E < 1:
        raise ValueError("Need at least 1 edge.")
    print(f"Enter each edge as:  u  v  weight  (0-indexed, vertices 0 to {V-1})")
    edges = []
    for i in range(E):
        raw = input(f"  Edge {i+1}: ").split()
        if len(raw) != 3:
            raise ValueError(f"Edge {i+1}: expected exactly 3 values (u v weight), got {len(raw)}.")
        try:
            u, v, w = int(raw[0]), int(raw[1]), int(raw[2])
        except ValueError:
            raise ValueError(f"Edge {i+1}: all values must be integers.")
        if not (0 <= u < V):
            raise ValueError(f"Edge {i+1}: vertex {u} out of range (0 to {V-1}).")
        if not (0 <= v < V):
            raise ValueError(f"Edge {i+1}: vertex {v} out of range (0 to {V-1}).")
        if u == v:
            raise ValueError(f"Edge {i+1}: self-loops are not allowed.")
        if w < 0:
            raise ValueError(f"Edge {i+1}: negative weight {w} is not allowed.")
        edges.append((u, v, w))
    return V, edges

def make_uf(n):
    """Create Union-Find data structure"""
    return list(range(n)), [0] * n

def uf_find(parent, x):
    """Find with path compression"""
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x

def uf_union(parent, rank, a, b):
    """Union by rank"""
    ra, rb = uf_find(parent, a), uf_find(parent, b)
    if ra == rb:
        return False
    if rank[ra] < rank[rb]:
        ra, rb = rb, ra
    parent[rb] = ra
    if rank[ra] == rank[rb]:
        rank[ra] += 1
    return True

# ═════════════════════════════════════════════════════════════════
# GREEDY GRAPH VISUALIZATION & BUILDER
# ═════════════════════════════════════════════════════════════════

def draw_graph_state(title, edges_list, selected_edges, current_edge=None, extra_info=""):
    """Visualize graph state during algorithm execution"""
    clear_screen()
    print(f"{BOLD}{CYAN}=== {title} ==={ENDC}")
    if extra_info: print(f"{extra_info}\n")
    print(f"{BOLD}{'Edge':<10} {'Weight':<10} {'Status'}{ENDC}")
    print("-" * 40)
    
    for u, v, w in edges_list:
        status = ""
        color = ENDC
        
        is_selected = any((e[0]==u and e[1]==v) or (e[0]==v and e[1]==u) for e in selected_edges)
        
        if current_edge and ((current_edge[0]==u and current_edge[1]==v) or (current_edge[0]==v and current_edge[1]==u)):
            color = YELLOW
            status = "<- Checking..."
        elif is_selected:
            color = GREEN
            status = "✔ INCLUDED"
        
        print(f"{color}{u} -- {v:<5} {w:<10} {status}{ENDC}")
    print("\n")

def build_custom_graph():
    """Build a weighted undirected graph interactively"""
    clear_screen()
    typewriter(f"{BOLD}{CYAN}=== CUSTOM GRAPH BUILDER ==={ENDC}")
    typewriter("Let's build your graph edge by edge.\n")
    
    while True:
        try:
            num_edges = int(input(f"How many edges are in your graph? {YELLOW}"))
            if num_edges <= 0:
                print(f"{FAIL}You need at least 1 edge!{ENDC}")
                continue
            break
        except ValueError:
            print(f"{FAIL}Please enter a valid number.{ENDC}")
            
    print(f"\n{ENDC}Enter each edge in this format: {BOLD}StartNode EndNode Weight{ENDC}")
    print(f"Example: {YELLOW}A B 5{ENDC} (Spaces in between)")
    print("-" * 40)
    
    nodes_set = set()
    edges = []
    
    for i in range(num_edges):
        while True:
            user_in = input(f"{ENDC}Edge {i+1}: {GREEN}").strip().split()
            if len(user_in) != 3:
                print(f"{FAIL}Invalid format. Need 3 values separated by spaces.{ENDC}")
                continue
            
            u, v, w_str = user_in[0].upper(), user_in[1].upper(), user_in[2]
            try:
                w = int(w_str)
                edges.append((u, v, w))
                nodes_set.add(u)
                nodes_set.add(v)
                break
            except ValueError:
                print(f"{FAIL}Weight must be a number! Try again.{ENDC}")
                
    nodes = sorted(list(nodes_set))
    adj = {n: {} for n in nodes}
    for u, v, w in edges:
        adj[u][v] = w
        adj[v][u] = w
        
    print(f"\n{BOLD}{GREEN}Graph Built Successfully!{ENDC}")
    print(f"Nodes detected: {nodes}")
    time.sleep(1.5)
    return nodes, edges, adj

# ═════════════════════════════════════════════════════════════════
# SEARCHING ALGORITHMS
# ═════════════════════════════════════════════════════════════════

def render_bars(arr, target=None, checking_idx=-1, checking_idx2=-1, low=-1, high=-1, found_idx=-1):
    """Render numbers only (no bars) for searching"""
    if not arr: return
    print(f" {CYAN}[ SEQUENCE VIEW ]{ENDC}")
    formatted_seq = []
    for i, x in enumerate(arr):
        if i == found_idx: formatted_seq.append(f"{GREEN}[{x}]{ENDC}")
        elif i == checking_idx or i == checking_idx2: formatted_seq.append(f"{FAIL}>{x}<{ENDC}")
        else: formatted_seq.append(str(x))
    print(f" {' → '.join(formatted_seq)}")
    print(f"{HEADER}{'-'*50}{ENDC}")
    print(f" {YELLOW}ANALYZING DATASET... (Target: {target}){ENDC}\n")
    for i, val in enumerate(arr):
        icon = ">" 
        color = BLUE
        if i == found_idx:
            color = GREEN
            icon = "[+]" 
        elif i == checking_idx or i == checking_idx2:
            color = FAIL
            icon = "[x]" 
        elif low <= i <= high and low != -1:
            color = CYAN
            icon = "%" 
        line = f" {icon} Index [{i:02d}] = {color}{val:03d}{ENDC}"
        print(line)
    print(f"\n{HEADER}{'-'*50}{ENDC}")

def linear_search():
    print_note("LINEAR SEARCH", "Scanning every element sequentially.")
    print(f"\n {BOLD}Algorithm Formula:{ENDC}")
    print(f" {CYAN}Check each element: arr[0], arr[1], arr[2], ... arr[n-1]{ENDC}")
    print(f" {YELLOW}Time Complexity: O(n) | Space: O(1){ENDC}\n")
    
    raw = input(" > Enter dataset (space separated): ")
    arr = [int(x) for x in raw.split()]
    target = int(input(" > Target Value: "))
    
    for i in range(len(arr)):
        clear_screen()
        explanation = f"Step {i+1}: Checking arr[{i}]={arr[i]} against target={target}"
        render_bars(arr, target, checking_idx=i)
        print(f"\n {YELLOW}→ {explanation}{ENDC}")
        print(f" {CYAN}Comparison: arr[{i}] == {target}? → {arr[i] == target}{ENDC}")
        time.sleep(0.3)
        
        if arr[i] == target:
            clear_screen()
            render_bars(arr, target, found_idx=i)
            print(f"\n {GREEN}✓ Match Found!{ENDC}")
            print(f" {CYAN}arr[{i}] = {target}{ENDC}")
            typewriter(f" [+] SUCCESS: Found {target} at Index {i}", color=GREEN)
            return
    
    print(f"\n {FAIL}✗ Target {target} not found after checking all {len(arr)} elements{ENDC}")
    typewriter(" [x] NOT FOUND: Target not in sequence", color=FAIL)

def binary_search():
    print_note("BINARY SEARCH", "Dividing search space in half repeatedly.")
    print(f"\n {BOLD}Algorithm Formula:{ENDC}")
    print(f" {CYAN}mid = (low + high) // 2{ENDC}")
    print(f" {CYAN}If arr[mid] == target → FOUND${ENDC}")
    print(f" {CYAN}If arr[mid] < target → search RIGHT (low = mid + 1)${ENDC}")
    print(f" {CYAN}If arr[mid] > target → search LEFT (high = mid - 1)${ENDC}")
    print(f" {YELLOW}Time Complexity: O(log n) | Space: O(1)${ENDC}\n")
    
    raw = input(f" > Enter dataset {CYAN}(will auto-sort){ENDC}: ")
    arr = sorted([int(x) for x in raw.split()])
    target = int(input(" > Target Value: "))
    
    low, high = 0, len(arr) - 1
    step = 0
    
    while low <= high:
        step += 1
        mid = (low + high) // 2
        clear_screen()
        render_bars(arr, target, checking_idx=mid, low=low, high=high)
        
        print(f"\n {BOLD}Step {step}:{ENDC}")
        print(f" {CYAN}Formula: mid = ({low} + {high}) // 2 = {mid}${ENDC}")
        print(f" {CYAN}Checking: arr[{mid}] = {arr[mid]} vs target = {target}${ENDC}")
        time.sleep(0.6)
        
        if arr[mid] == target:
            clear_screen()
            render_bars(arr, target, found_idx=mid)
            print(f"\n {GREEN}✓ MATCH FOUND!${ENDC}")
            print(f" {CYAN}arr[{mid}] = {target}${ENDC}")
            typewriter(f" [+] SUCCESS: Found {target} at Index {mid}", color=GREEN)
            return
        elif arr[mid] < target: 
            print(f" {YELLOW}→ arr[{mid}]={arr[mid]} < {target}, search RIGHT${ENDC}")
            print(f" {CYAN}New: low = {mid + 1}${ENDC}")
            low = mid + 1
        else: 
            print(f" {YELLOW}→ arr[{mid}]={arr[mid]} > {target}, search LEFT${ENDC}")
            print(f" {CYAN}New: high = {mid - 1}${ENDC}")
            high = mid - 1
    
    print(f"\n {FAIL}✗ Search failed: low > high ({low} > {high})${ENDC}")
    typewriter(" [x] NOT FOUND: Data point missing", color=FAIL)

def interpolation_search():
    print_note("INTERPOLATION SEARCH", "Estimating position based on value distribution.")
    print(f"\n {BOLD}Algorithm Formula:{ENDC}")
    print(f" {CYAN}pos = low + ((high - low) / (arr[high] - arr[low])) * (target - arr[low])${ENDC}")
    print(f" {CYAN}Assumes: Uniformly distributed data${ENDC}")
    print(f" {YELLOW}Time Complexity: O(log log n) best | O(n) worst${ENDC}\n")
    
    raw = input(f" > Enter dataset {CYAN}(will auto-sort){ENDC}: ")
    arr = sorted([int(x) for x in raw.split()])
    target = int(input(" > Target Value: "))
    
    low, high = 0, len(arr) - 1
    step = 0
    
    while low <= high and target >= arr[low] and target <= arr[high]:
        step += 1
        numerator = (high - low)
        denominator = (arr[high] - arr[low])
        if denominator == 0:
            pos = low
        else:
            pos = low + int((float(numerator) / denominator) * (target - arr[low]))
        
        # Clamp pos to valid range
        pos = max(low, min(pos, high))
        
        clear_screen()
        render_bars(arr, target, checking_idx=pos, low=low, high=high)
        
        print(f"\n {BOLD}Step {step}:{ENDC}")
        print(f" {CYAN}Low={low}, High={high}${ENDC}")
        print(f" {CYAN}Formula: pos = {low} + (({high}-{low})/({arr[high]}-{arr[low]})) * ({target}-{arr[low]})${ENDC}")
        print(f" {CYAN}pos = {low} + ({numerator}/{denominator}) * {target - arr[low]} = {pos}${ENDC}")
        print(f" {CYAN}Checking: arr[{pos}] = {arr[pos]} vs target = {target}${ENDC}")
        time.sleep(0.8)
        
        if arr[pos] == target:
            clear_screen()
            render_bars(arr, target, found_idx=pos)
            print(f"\n {GREEN}✓ MATCH FOUND!${ENDC}")
            print(f" {CYAN}arr[{pos}] = {target}${ENDC}")
            typewriter(f" [+] SUCCESS: Found at Index {pos}", color=GREEN)
            return
        
        if arr[pos] < target: 
            print(f" {YELLOW}→ arr[{pos}]={arr[pos]} < {target}, search RIGHT${ENDC}")
            low = pos + 1
        else: 
            print(f" {YELLOW}→ arr[{pos}]={arr[pos]} > {target}, search LEFT${ENDC}")
            high = pos - 1
    
    print(f"\n {FAIL}✗ Not found or out of bounds${ENDC}")
    typewriter(" [x] NOT FOUND: Out of bounds or missing", color=FAIL)

def jump_search():
    print_note("JUMP SEARCH", "Jumping in fixed-size blocks then linear search.")
    print(f"\n {BOLD}Algorithm Formula:{ENDC}")
    print(f" {CYAN}step = √n (square root of array length)${ENDC}")
    print(f" {CYAN}Jump forward by step until arr[jump] >= target${ENDC}")
    print(f" {CYAN}Then linear search in [jump-step, jump]${ENDC}")
    print(f" {YELLOW}Time Complexity: O(√n) | Space: O(1)${ENDC}\n")
    
    raw = input(f" > Enter dataset {CYAN}(will auto-sort){ENDC}: ")
    arr = sorted([int(x) for x in raw.split()])
    target = int(input(" > Target Value: "))
    
    n = len(arr)
    step = int(math.sqrt(n))
    print(f"\n {CYAN}Array length: {n}, Jump step: √{n} = {step}${ENDC}\n")
    time.sleep(0.5)
    
    prev = 0
    jump_step = 0
    
    print(f" {BLUE}PHASE 1: Finding the block...${ENDC}\n")
    time.sleep(0.3)
    
    while arr[min(step, n)-1] < target:
        clear_screen()
        explanation = f"Jump block {jump_step}: Checking arr[{min(step, n)-1}]={arr[min(step, n)-1]} vs {target}"
        render_bars(arr, target, checking_idx=min(step, n)-1, low=prev, high=min(step, n)-1)
        print(f"\n {YELLOW}→ {explanation}${ENDC}")
        print(f" {CYAN}arr[{min(step, n)-1}]={arr[min(step, n)-1]} < target={target}, jump further${ENDC}")
        time.sleep(0.6)
        prev = step
        step += int(math.sqrt(n))
        jump_step += 1
        if prev >= n: break
    
    print(f"\n {GREEN}Block found! Performing linear search in range [{prev}, {min(step, n)-1}]${ENDC}\n")
    print(f" {BLUE}PHASE 2: Linear search in block...${ENDC}\n")
    time.sleep(0.5)
    
    for i in range(prev, min(step, n)):
        clear_screen()
        render_bars(arr, target, checking_idx=i, low=prev, high=min(step, n)-1)
        explanation = f"Checking arr[{i}]={arr[i]} vs {target}"
        print(f"\n {YELLOW}→ {explanation}${ENDC}")
        time.sleep(0.4)
        
        if arr[i] == target:
            clear_screen()
            render_bars(arr, target, found_idx=i)
            print(f"\n {GREEN}✓ MATCH FOUND!${ENDC}")
            print(f" {CYAN}arr[{i}] = {target}${ENDC}")
            typewriter(f" [+] SUCCESS: Found at Index {i}", color=GREEN)
            return
    
    print(f"\n {FAIL}✗ Target not found in block${ENDC}")
    typewriter(" [x] NOT FOUND: Block exhausted", color=FAIL)

def exponential_search():
    print_note("EXPONENTIAL SEARCH", "Exponential range doubling then binary search.")
    print(f"\n {BOLD}Algorithm Formula:{ENDC}")
    print(f" {CYAN}Phase 1: Find range by exponential jumps (i = 1, 2, 4, 8, 16...)${ENDC}")
    print(f" {CYAN}Phase 2: Binary search in found range${ENDC}")
    print(f" {YELLOW}Time Complexity: O(log n) | Space: O(1)${ENDC}\n")
    
    raw = input(f" > Enter dataset {CYAN}(will auto-sort){ENDC}: ")
    arr = sorted([int(x) for x in raw.split()])
    target = int(input(" > Target Value: "))
    
    if arr[0] == target:
        clear_screen()
        render_bars(arr, target, found_idx=0)
        print(f"\n {GREEN}✓ Found at index 0!${ENDC}")
        typewriter(f" [+] SUCCESS: Found {target} at Index 0", color=GREEN)
        return
    
    n, i = len(arr), 1
    print(f" {BLUE}PHASE 1: Finding exponential range...${ENDC}\n")
    time.sleep(0.3)
    
    step = 0
    while i < n and arr[i] <= target:
        step += 1
        clear_screen()
        render_bars(arr, target, checking_idx=i)
        print(f"\n {YELLOW}Step {step}: i = 2^{step-1} = {i}${ENDC}")
        print(f" {CYAN}arr[{i}] = {arr[i]} vs target = {target}${ENDC}")
        print(f" {CYAN}arr[{i}] <= target? {arr[i] <= target} → doubling range${ENDC}")
        time.sleep(0.6)
        i = i * 2
    
    print(f"\n {GREEN}Range found: [{i//2}, {min(i, n-1)}]${ENDC}\n")
    print(f" {BLUE}PHASE 2: Binary search in range...${ENDC}\n")
    time.sleep(0.5)
    
    low, high = i // 2, min(i, n - 1)
    binary_step = 0
    
    while low <= high:
        binary_step += 1
        mid = (low + high) // 2
        clear_screen()
        render_bars(arr, target, checking_idx=mid, low=low, high=high)
        
        print(f"\n {BOLD}Binary Step {binary_step}:{ENDC}")
        print(f" {CYAN}mid = ({low} + {high}) // 2 = {mid}${ENDC}")
        print(f" {CYAN}arr[{mid}] = {arr[mid]} vs target = {target}${ENDC}")
        time.sleep(0.6)
        
        if arr[mid] == target:
            clear_screen()
            render_bars(arr, target, found_idx=mid)
            print(f"\n {GREEN}✓ MATCH FOUND!${ENDC}")
            typewriter(f" [+] SUCCESS: Found at Index {mid}", color=GREEN)
            return
        elif arr[mid] < target: 
            print(f" {YELLOW}→ {arr[mid]} < {target}, search RIGHT${ENDC}")
            low = mid + 1
        else: 
            print(f" {YELLOW}→ {arr[mid]} > {target}, search LEFT${ENDC}")
            high = mid - 1
    
    print(f"\n {FAIL}✗ Not found after exponential + binary search${ENDC}")
    typewriter(" [x] NOT FOUND: Search exhausted", color=FAIL)

def ternary_search():
    print_note("TERNARY SEARCH", "Dividing search space into three parts repeatedly.")
    print(f"\n {BOLD}Algorithm Formula:{ENDC}")
    print(f" {CYAN}mid1 = low + (high - low) // 3${ENDC}")
    print(f" {CYAN}mid2 = high - (high - low) // 3${ENDC}")
    print(f" {CYAN}Compare target with both mid points${ENDC}")
    print(f" {YELLOW}Time Complexity: O(log₃ n) | Space: O(1)${ENDC}\n")
    
    raw = input(f" > Enter dataset {CYAN}(will auto-sort){ENDC}: ")
    arr = sorted([int(x) for x in raw.split()])
    target = int(input(" > Target Value: "))
    
    low, high = 0, len(arr) - 1
    step = 0
    
    while low <= high:
        step += 1
        mid1 = low + (high - low) // 3
        mid2 = high - (high - low) // 3
        
        clear_screen()
        render_bars(arr, target, checking_idx=mid1, checking_idx2=mid2, low=low, high=high)
        
        print(f"\n {BOLD}Step {step}:{ENDC}")
        print(f" {CYAN}Low={low}, High={high}${ENDC}")
        print(f" {CYAN}Formula: mid1 = {low} + ({high}-{low})//3 = {mid1}${ENDC}")
        print(f" {CYAN}Formula: mid2 = {high} - ({high}-{low})//3 = {mid2}${ENDC}")
        print(f" {CYAN}Checking: arr[{mid1}]={arr[mid1]} and arr[{mid2}]={arr[mid2]} vs target={target}${ENDC}")
        time.sleep(0.6)
        
        if arr[mid1] == target:
            clear_screen()
            render_bars(arr, target, found_idx=mid1)
            print(f"\n {GREEN}✓ MATCH FOUND at mid1!${ENDC}")
            print(f" {CYAN}arr[{mid1}] = {target}${ENDC}")
            typewriter(f" [+] SUCCESS: Found {target} at Index {mid1}", color=GREEN)
            return
        elif arr[mid2] == target:
            clear_screen()
            render_bars(arr, target, found_idx=mid2)
            print(f"\n {GREEN}✓ MATCH FOUND at mid2!${ENDC}")
            print(f" {CYAN}arr[{mid2}] = {target}${ENDC}")
            typewriter(f" [+] SUCCESS: Found {target} at Index {mid2}", color=GREEN)
            return
        elif target < arr[mid1]:
            print(f" {YELLOW}→ target={target} < arr[{mid1}]={arr[mid1]}, search LEFT$$")
            print(f" {CYAN}New: high = {mid1-1}${ENDC}")
            high = mid1 - 1
        elif target > arr[mid2]:
            print(f" {YELLOW}→ target={target} > arr[{mid2}]={arr[mid2]}, search RIGHT${ENDC}")
            print(f" {CYAN}New: low = {mid2+1}${ENDC}")
            low = mid2 + 1
        else:
            print(f" {YELLOW}→ target between mid1 and mid2, search MIDDLE${ENDC}")
            print(f" {CYAN}New: low = {mid1+1}, high = {mid2-1}${ENDC}")
            low = mid1 + 1
            high = mid2 - 1
    
    print(f"\n {FAIL}✗ Not found: search space exhausted${ENDC}")
    typewriter(" [x] NOT FOUND: Target not in sequence", color=FAIL)

# ═════════════════════════════════════════════════════════════════
# SORTING ALGORITHMS
# ═════════════════════════════════════════════════════════════════

def render_sort_bars(arr, title="SORTING", highlighting=None, explanation=""):
    """Render numbers only for sorting with step-by-step explanation"""
    if not arr: return
    clear_screen()
    print(f" {HEADER}[ {title} ]{ENDC}")
    print(f" {CYAN}Current State: {' '.join(map(str, arr))}{ENDC}\n")
    
    # Show explanation
    if explanation:
        print(f" {YELLOW}→ {explanation}{ENDC}\n")
    
    for i, val in enumerate(arr):
        color = BLUE
        icon = "  "
        marker = ""
        
        if highlighting and i in highlighting:
            if len(highlighting) >= 2 and highlighting[0] == highlighting[1]:
                color = GREEN
                marker = " (✓ SORTED)"
            elif len(highlighting) >= 2:
                if i == highlighting[0]:
                    color = YELLOW
                    marker = " (1st)"
                elif i == highlighting[1]:
                    color = FAIL
                    marker = " (2nd)"
            else:
                color = FAIL  
                marker = " (checking)"
                icon = ">>"
        
        line = f" {icon} [{i:02d}] = {color}{val:02d}{ENDC}{marker}"
        print(line)
    print(f"\n{HEADER}{'='*50}{ENDC}")

def choose_sort_order(algorithm="SORT"):
    print(f"\n {BOLD}{algorithm} Order Options:{ENDC}")
    print("  [1] Ascending")
    print("  [2] Descending")
    choice = input(" > Enter choice (1-2): ").strip()
    if choice == '1':
        return True
    if choice == '2':
        return False
    raise ValueError("Invalid choice. Please enter 1 or 2.")


def bubble_sort():
    try:
        data = input(f"\n {BOLD}Enter numbers separated by spaces: {ENDC}")
        arr = [int(x) for x in data.split()]
        if not arr: raise ValueError("Array cannot be empty.")
        ascending = choose_sort_order("Bubble Sort")
        n = len(arr)
        for i in range(n):
            swapped = False
            for j in range(0, n - i - 1):
                order_text = "ascending" if ascending else "descending"
                explanation = f"Comparing arr[{j}]={arr[j]} and arr[{j+1}]={arr[j+1]} (need {order_text})"
                render_sort_bars(arr, f"BUBBLE SORT - Pass {i+1}", highlighting=[j, j+1], explanation=explanation)
                time.sleep(0.3)
                if (arr[j] > arr[j + 1]) == ascending:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
                    explanation = f"SWAPPED! arr[{j}] and arr[{j+1}]"
                    render_sort_bars(arr, f"BUBBLE SORT - Pass {i+1}", highlighting=[j, j+1], explanation=explanation)
                    time.sleep(0.3)
                    swapped = True
            if not swapped:
                explanation = "Array is sorted! No swaps in this pass."
                render_sort_bars(arr, "BUBBLE SORT", highlighting=[], explanation=explanation)
                time.sleep(0.5)
                break
        render_sort_bars(arr, f"BUBBLE SORT - COMPLETE", explanation="✓ Array is now sorted!")
        typewriter(" [+] Sort Complete!", color=GREEN)
    except ValueError as e:
        print(f" {FAIL}Error: {e}{ENDC}")

def selection_sort():
    try:
        data = input(f"\n {BOLD}Enter numbers separated by spaces: {ENDC}")
        arr = [int(x) for x in data.split()]
        if not arr: raise ValueError("Array cannot be empty.")
        ascending = choose_sort_order("Selection Sort")
        n = len(arr)
        for i in range(n):
            min_idx = i
            explanation = f"Finding min element from index {i} onwards..."
            render_sort_bars(arr, f"SELECTION SORT - Round {i+1}", highlighting=[i], explanation=explanation)
            time.sleep(0.2)
            
            for j in range(i + 1, n):
                comparison = "minimum" if ascending else "maximum"
                explanation = f"Comparing arr[{j}]={arr[j]} with current {comparison} arr[{min_idx}]={arr[min_idx]}"
                render_sort_bars(arr, f"SELECTION SORT - Round {i+1}", highlighting=[i, j], explanation=explanation)
                time.sleep(0.2)
                if (arr[j] < arr[min_idx]) == ascending:
                    min_idx = j
                    explanation = f"Found new {comparison}! arr[{j}]={arr[j]}"
                    render_sort_bars(arr, f"SELECTION SORT - Round {i+1}", highlighting=[i, min_idx], explanation=explanation)
                    time.sleep(0.2)
            
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
            explanation = f"Swapped arr[{i}] and arr[{min_idx}] → {comparison} element placed at position {i}"
            render_sort_bars(arr, f"SELECTION SORT - Round {i+1}", highlighting=[i, i], explanation=explanation)
            time.sleep(0.3)
            
        render_sort_bars(arr, "SELECTION SORT - COMPLETE", explanation="✓ Array is now sorted!")
        typewriter(" [+] Sort Complete!", color=GREEN)
    except ValueError as e:
        print(f" {FAIL}Error: {e}{ENDC}")

def insertion_sort():
    try:
        data = input(f"\n {BOLD}Enter numbers separated by spaces: {ENDC}")
        arr = [int(x) for x in data.split()]
        if not arr: raise ValueError("Array cannot be empty.")
        ascending = choose_sort_order("Insertion Sort")
        
        for i in range(1, len(arr)):
            key = arr[i]
            explanation = f"Inserting arr[{i}]={key} into sorted portion (index 0 to {i-1})"
            render_sort_bars(arr, f"INSERTION SORT - Round {i}", highlighting=[i], explanation=explanation)
            time.sleep(0.3)
            
            j = i - 1
            while j >= 0 and ((key < arr[j]) == ascending):
                comparison = "smaller" if ascending else "larger"
                explanation = f"arr[{j}]={arr[j]} is {comparison} than key={key}, shifting right"
                render_sort_bars(arr, f"INSERTION SORT - Round {i}", highlighting=[j, j+1], explanation=explanation)
                time.sleep(0.2)
                arr[j + 1] = arr[j]
                j -= 1
            
            arr[j + 1] = key
            explanation = f"Key {key} inserted at position {j+1}"
            render_sort_bars(arr, f"INSERTION SORT - Round {i}", highlighting=[j+1, j+1], explanation=explanation)
            time.sleep(0.3)
            
        render_sort_bars(arr, "INSERTION SORT - COMPLETE", explanation="✓ Array is now sorted!")
        typewriter(" [+] Sort Complete!", color=GREEN)
    except ValueError as e:
        print(f" {FAIL}Error: {e}{ENDC}")

def merge_sort():
    try:
        data = input(f"\n {BOLD}Enter numbers separated by spaces: {ENDC}")
        arr = [int(x) for x in data.split()]
        if not arr: raise ValueError("Array cannot be empty.")
        ascending = choose_sort_order("Merge Sort")
        
        def merge(data, l, m, r):
            left_part, right_part = data[l:m+1], data[m+1:r+1]
            i = j = 0
            k = l
            explanation = f"Merging left=[{', '.join(map(str, left_part))}] with right=[{', '.join(map(str, right_part))}]"
            render_sort_bars(data, "MERGE SORT (MERGING)", highlighting=[k], explanation=explanation)
            time.sleep(0.2)
            
            while i < len(left_part) and j < len(right_part):
                explanation = f"Comparing left[{i}]={left_part[i]} vs right[{j}]={right_part[j]}"
                render_sort_bars(data, "MERGE SORT (MERGING)", highlighting=[k], explanation=explanation)
                time.sleep(0.2)
                if (left_part[i] <= right_part[j]) == ascending:
                    data[k] = left_part[i]
                    explanation = f"Picked {left_part[i]} from left array"
                    i += 1
                else:
                    data[k] = right_part[j]
                    explanation = f"Picked {right_part[j]} from right array"
                    j += 1
                render_sort_bars(data, "MERGE SORT (MERGING)", highlighting=[k], explanation=explanation)
                time.sleep(0.2)
                k += 1
                
            while i < len(left_part): 
                data[k] = left_part[i]
                explanation = f"Copying remaining left: {left_part[i]}"
                render_sort_bars(data, "MERGE SORT (MERGING)", highlighting=[k], explanation=explanation)
                time.sleep(0.15)
                i += 1
                k += 1
            while j < len(right_part): 
                data[k] = right_part[j]
                explanation = f"Copying remaining right: {right_part[j]}"
                render_sort_bars(data, "MERGE SORT (MERGING)", highlighting=[k], explanation=explanation)
                time.sleep(0.15)
                j += 1
                k += 1

        def split_and_merge(data, l, r, depth=0):
            if l < r:
                m = (l + r) // 2
                explanation = f"Splitting range [{l}...{r}] into [{l}...{m}] and [{m+1}...{r}]"
                render_sort_bars(data, f"MERGE SORT (SPLITTING - Level {depth})", highlighting=[], explanation=explanation)
                time.sleep(0.2)
                split_and_merge(data, l, m, depth+1)
                split_and_merge(data, m + 1, r, depth+1)
                merge(data, l, m, r)

        split_and_merge(arr, 0, len(arr)-1)
        render_sort_bars(arr, "MERGE SORT - COMPLETE", explanation="✓ Array is now sorted!")
        typewriter(" [+] Sort Complete!", color=GREEN)
    except ValueError as e:
        print(f" {FAIL}Error: {e}{ENDC}")

def quick_sort():
    try:
        data = input(f"\n {BOLD}Enter numbers separated by spaces: {ENDC}")
        arr = [int(x) for x in data.split()]
        if not arr: raise ValueError("Array cannot be empty.")
        ascending = choose_sort_order("Quick Sort")
        
        def partition(data, low, high):
            pivot = data[high]
            explanation = f"Partition with pivot={pivot} (at index {high})"
            render_sort_bars(data, f"QUICK SORT (PARTITIONING)", highlighting=[high], explanation=explanation)
            time.sleep(0.2)
            
            i = low - 1
            for j in range(low, high):
                comparison = "less" if ascending else "greater"
                explanation = f"Comparing arr[{j}]={data[j]} vs pivot={pivot} (should be {comparison}?)"
                render_sort_bars(data, "QUICK SORT", highlighting=[j, high], explanation=explanation)
                time.sleep(0.2)
                if (data[j] < pivot) == ascending:
                    i += 1
                    data[i], data[j] = data[j], data[i]
                    explanation = f"Swapped arr[{i}]={data[j]} and arr[{j}]={data[i]}"
                    render_sort_bars(data, "QUICK SORT", highlighting=[i, j], explanation=explanation)
                    time.sleep(0.2)
            
            data[i+1], data[high] = data[high], data[i+1]
            explanation = f"Pivot {pivot} placed at final position {i+1}"
            render_sort_bars(data, "QUICK SORT", highlighting=[i+1, i+1], explanation=explanation)
            time.sleep(0.3)
            return i + 1

        def sort_logic(data, low, high):
            if low < high:
                pi = partition(data, low, high)
                sort_logic(data, low, pi - 1)
                sort_logic(data, pi + 1, high)

        sort_logic(arr, 0, len(arr)-1)
        render_sort_bars(arr, "QUICK SORT - COMPLETE", explanation="✓ Array is now sorted!")
        typewriter(" [+] Sort Complete!", color=GREEN)
    except ValueError as e:
        print(f" {FAIL}Error: {e}{ENDC}")

def heap_sort():
    try:
        data = input(f"\n {BOLD}Enter numbers separated by spaces: {ENDC}")
        arr = [int(x) for x in data.split()]
        if not arr: raise ValueError("Array cannot be empty.")
        ascending = choose_sort_order("Heap Sort")
        n = len(arr)

        def heapify(data, n, i, ascending):
            root = i
            l, r = 2 * i + 1, 2 * i + 2
            
            heap_type = "MAX HEAP" if ascending else "MIN HEAP"
            explanation = f"Heapifying node {i} (value={data[i]}) in {heap_type}"
            render_sort_bars(data, f"HEAP SORT (BUILD {heap_type})", highlighting=[i, l if l < n else i, r if r < n else i], explanation=explanation)
            time.sleep(0.2)
            
            if ascending:
                if l < n and data[root] < data[l]:
                    explanation = f"Left child {data[l]} > root {data[root]}, swapping"
                    render_sort_bars(data, f"HEAP SORT (BUILD {heap_type})", highlighting=[root, l], explanation=explanation)
                    time.sleep(0.2)
                    root = l
                if r < n and data[root] < data[r]:
                    explanation = f"Right child {data[r]} > current max {data[root]}, swapping"
                    render_sort_bars(data, f"HEAP SORT (BUILD {heap_type})", highlighting=[root, r], explanation=explanation)
                    time.sleep(0.2)
                    root = r
            else:
                if l < n and data[root] > data[l]:
                    explanation = f"Left child {data[l]} < root {data[root]}, swapping"
                    render_sort_bars(data, f"HEAP SORT (BUILD {heap_type})", highlighting=[root, l], explanation=explanation)
                    time.sleep(0.2)
                    root = l
                if r < n and data[root] > data[r]:
                    explanation = f"Right child {data[r]} < current min {data[root]}, swapping"
                    render_sort_bars(data, f"HEAP SORT (BUILD {heap_type})", highlighting=[root, r], explanation=explanation)
                    time.sleep(0.2)
                    root = r
            
            if root != i:
                data[i], data[root] = data[root], data[i]
                explanation = f"Swapped root with child at {root}"
                render_sort_bars(data, f"HEAP SORT (BUILD {heap_type})", highlighting=[i, root], explanation=explanation)
                time.sleep(0.2)
                heapify(data, n, root, ascending)

        # Build heap
        explanation_build = f"Building {'MAX' if ascending else 'MIN'} heap..."
        render_sort_bars(arr, "HEAP SORT (BUILDING HEAP)", explanation=explanation_build)
        time.sleep(0.3)
        
        for i in range(n // 2 - 1, -1, -1):
            heapify(arr, n, i, ascending)
        
        # Extract elements from heap
        for i in range(n - 1, 0, -1):
            arr[i], arr[0] = arr[0], arr[i]
            mode = "MAX HEAP" if ascending else "MIN HEAP"
            explanation = f"Extracted {'maximum' if ascending else 'minimum'} {arr[i]} from heap to position {i}"
            render_sort_bars(arr, f"HEAP SORT (EXTRACTING - {mode})", highlighting=[0, i], explanation=explanation)
            time.sleep(0.3)
            heapify(arr, i, 0, ascending)
        
        render_sort_bars(arr, "HEAP SORT - COMPLETE", explanation="✓ Array is now sorted!")
        typewriter(" [+] Sort Complete!", color=GREEN)
    except ValueError as e:
        print(f" {FAIL}Error: {e}{ENDC}")

# ═════════════════════════════════════════════════════════════════
# GREEDY STANDARD ALGORITHMS
# ═════════════════════════════════════════════════════════════════

def fractional_knapsack():
    print_note("Fractional Knapsack", "Pick items with highest value/weight ratio.")
    print(f"\n {BOLD}Greedy Formula:{ENDC}")
    print(f" {CYAN}1. Calculate ratio = value / weight for each item${ENDC}")
    print(f" {CYAN}2. Sort items by ratio (descending)${ENDC}")
    print(f" {CYAN}3. Select items: full if fits, partial otherwise${ENDC}")
    print(f" {YELLOW}Approach: Always pick highest value-per-weight${ENDC}\n")
    try:
        n = int(input("Enter number of items: "))
        if n <= 0: raise ValueError("Number of items must be positive.")
        items = []
        for i in range(n):
            val = float(input(f"Value of item {i+1}: "))
            wt = float(input(f"Weight of item {i+1}: "))
            if wt <= 0: raise ValueError("Weight must be greater than zero.")
            items.append({'id': i+1, 'v': val, 'w': wt, 'ratio': val/wt})
        
        capacity = float(input("Enter max capacity: "))
        if capacity < 0: raise ValueError("Capacity cannot be negative.")
        
        items.sort(key=lambda x: x['ratio'], reverse=True)
        
        print(f"\n {BLUE}Sorted by ratio (value/weight):{ENDC}")
        for item in items:
            print(f" Item {item['id']}: Value=${item['v']:.1f}, Weight={item['w']:.1f}kg, Ratio={item['ratio']:.2f}")
        
        print(f"\n {BLUE}Selecting items:{ENDC}\n")
        total_value = 0
        for item in items:
            if capacity <= 0: break
            if item['w'] <= capacity:
                capacity -= item['w']
                total_value += item['v']
                print(f" {GREEN}[+] Full Item {item['id']}: +${item['v']:.1f} (Weight: {item['w']:.1f})${ENDC}")
                print(f"     Remaining capacity: {capacity:.2f}kg")
            else:
                fraction = capacity / item['w']
                partial_value = item['v'] * fraction
                total_value += partial_value
                print(f" {YELLOW}[%] Partial Item {item['id']}: {fraction*100:.1f}% = +${partial_value:.2f}${ENDC}")
                print(f"     Took {fraction*100:.1f}% of {item['w']:.1f}kg")
                capacity = 0
        
        print(f"\n {CYAN}Total Value: ${total_value:.2f}${ENDC}")
        typewriter(f"{GREEN}Final Max Value: ${total_value:.2f}{ENDC}", color=GREEN)
    except ValueError as e:
        print(f"{FAIL}Input Error: {e}{ENDC}")

def activity_selection():
    print_note("Activity Selection", "Pick activities with earliest finish time.")
    print(f"\n {BOLD}Greedy Formula:{ENDC}")
    print(f" {CYAN}1. Sort activities by finish time (ascending)${ENDC}")
    print(f" {CYAN}2. Select first activity${ENDC}")
    print(f" {CYAN}3. For each next activity: if start >= last_finish, select it${ENDC}")
    print(f" {YELLOW}Approach: Always pick activity ending earliest${ENDC}\n")
    try:
        n = int(input("Enter number of activities: "))
        if n <= 0: raise ValueError("Must have at least one activity.")
        activities = []
        for i in range(n):
            s = int(input(f"Start time {i+1}: "))
            e = int(input(f"End time {i+1}: "))
            if s >= e: raise ValueError("Start time must be less than End time.")
            activities.append({'id': i+1, 's': s, 'e': e})
        
        activities.sort(key=lambda x: x['e'])
        
        print(f"\n {BLUE}Sorted by finish time:{ENDC}")
        for a in activities:
            print(f" Activity {a['id']}: Start={a['s']}, End={a['e']}")
        
        selected = [activities[0]]
        print(f"\n {GREEN}[+] Selected Activity {activities[0]['id']} (Start={activities[0]['s']}, End={activities[0]['e']})${ENDC}")
        
        for i in range(1, n):
            if activities[i]['s'] >= selected[-1]['e']:
                selected.append(activities[i])
                print(f" {GREEN}[+] Activity {activities[i]['id']} (Start={activities[i]['s']}, End={activities[i]['e']}) fits!${ENDC}")
                print(f"     Condition: {activities[i]['s']} >= {selected[-2]['e']} ✓")
            else:
                print(f" {FAIL}[x] Activity {activities[i]['id']} (Start={activities[i]['s']}, End={activities[i]['e']}) overlaps!${ENDC}")
                print(f"     Conflict: {activities[i]['s']} < {selected[-1]['e']} ✗")
        
        res = [str(a['id']) for a in selected]
        print(f"\n {CYAN}Selected Activities: {', '.join(res)}${ENDC}")
        typewriter(f"{GREEN}Optimal Schedule: {', '.join(res)}{ENDC}", color=GREEN)
    except ValueError as e:
        print(f"{FAIL}Input Error: {e}{ENDC}")

def egyptian_fraction():
    print_note("Egyptian Fractions", "Subtract largest unit fraction possible.")
    print(f"\n {BOLD}Greedy Formula:{ENDC}")
    print(f" {CYAN}1. Find largest unit fraction (1/x) <= current fraction${ENDC}")
    print(f" {CYAN}2. Formula: x = ceil(denominator / numerator)${ENDC}")
    print(f" {CYAN}3. Subtract 1/x from fraction, repeat until 0${ENDC}")
    print(f" {YELLOW}Approach: Always pick largest unit fraction first${ENDC}\n")
    try:
        nr = int(input("Numerator: "))
        dr = int(input("Denominator: "))
        if dr == 0: raise ZeroDivisionError("Denominator cannot be zero.")
        if nr >= dr: raise ValueError("Need proper fraction (Numerator < Denominator).")
        if nr <= 0 or dr <= 0: raise ValueError("Please use positive integers.")
        
        print(f"\n {BLUE}Converting {nr}/{dr} to Egyptian fraction:{ENDC}\n")
        
        res = []
        step = 0
        while nr != 0:
            step += 1
            x = math.ceil(dr / nr)
            res.append(f"1/{x}")
            print(f" {BOLD}Step {step}:{ENDC}")
            print(f" {CYAN}Current fraction: {nr}/{dr}${ENDC}")
            print(f" {CYAN}Formula: x = ceil({dr}/{nr}) = {x}${ENDC}")
            print(f" {GREEN}→ Add 1/{x}${ENDC}")
            nr = x * nr - dr
            dr = dr * x
            if nr != 0:
                print(f" {CYAN}Remaining: {nr}/{dr}\n${ENDC}")
        
        print(f"\n {CYAN}Result: {' + '.join(res)}${ENDC}")
        typewriter(f"{GREEN}Result: {' + '.join(res)}{ENDC}", color=GREEN)
    except (ValueError, ZeroDivisionError) as e:
        print(f"{FAIL}Error: {e}{ENDC}")

def traveling_salesman():
    print_note("Traveling Salesman (Greedy)", "Always pick closest unvisited city.")
    print(f"\n {BOLD}Greedy Formula:{ENDC}")
    print(f" {CYAN}1. Start from city 0${ENDC}")
    print(f" {CYAN}2. Repeat: pick nearest unvisited city${ENDC}")
    print(f" {CYAN}3. After all cities, return to city 0${ENDC}")
    print(f" {YELLOW}Approach: Always go to closest city next${ENDC}\n")
    try:
        n = int(input("Number of cities: "))
        if n < 2: raise ValueError("Need at least 2 cities.")
        adj = []
        for i in range(n):
            row = list(map(int, input(f"Distances from City {i} to all {n} cities (space separated): ").split()))
            if len(row) != n: raise ValueError(f"Each row must have exactly {n} values.")
            adj.append(row)
        
        visited = [False] * n
        curr, path, total = 0, [0], 0
        visited[0] = True
        
        print(f"\n {BLUE}Building path from city 0:{ENDC}\n")
        
        for step in range(n-1):
            nearest, min_d = -1, float('inf')
            print(f" {BOLD}Step {step+1}:{ENDC} At City {curr}")
            print(f" {CYAN}Unvisited cities and distances: ", end="")
            options = []
            for i in range(n):
                if not visited[i]:
                    options.append(f"City{i}({adj[curr][i]}km)")
                    if adj[curr][i] < min_d:
                        min_d, nearest = adj[curr][i], i
            print(", ".join(options) + f"${ENDC}\n")
            
            if nearest == -1: raise ValueError("City is unreachable.")
            curr = nearest
            visited[curr] = True
            path.append(curr)
            total += min_d
            print(f" {GREEN}→ Chose City {curr} (closest: {min_d}km)${ENDC}\n")
        
        return_cost = adj[path[-1]][0]
        total += return_cost
        path.append(0)
        print(f" {YELLOW}Return to City 0: {return_cost}km${ENDC}\n")
        
        print(f" {CYAN}Full Path: {' → '.join(map(str, path))}${ENDC}")
        print(f" {CYAN}Total Distance: {total}km${ENDC}")
        typewriter(f"{GREEN}Path: {'->'.join(map(str,path))} | Total Cost: {total}{ENDC}", color=GREEN)
    except ValueError as e:
        print(f"{FAIL}Input Error: {e}{ENDC}")

def job_sequencing():
    print_note("Job Sequencing", "Prioritize highest profit and schedule late.")
    print(f"\n {BOLD}Greedy Formula:{ENDC}")
    print(f" {CYAN}1. Sort jobs by profit (descending)${ENDC}")
    print(f" {CYAN}2. For each job, find latest available slot before deadline${ENDC}")
    print(f" {CYAN}3. Schedule job in that slot${ENDC}")
    print(f" {YELLOW}Approach: Maximize profit, schedule as late as possible${ENDC}\n")
    try:
        n = int(input("Number of jobs: "))
        if n <= 0: raise ValueError("Need at least one job.")
        jobs = []
        for i in range(n):
            p = int(input(f"Profit of job {i+1}: "))
            d = int(input(f"Deadline of job {i+1}: "))
            if p < 0 or d <= 0: raise ValueError("Profit >= 0 and Deadline >= 1.")
            jobs.append({'id': i+1, 'p': p, 'd': d})
        
        jobs.sort(key=lambda x: x['p'], reverse=True)
        
        print(f"\n {BLUE}Sorted by profit (descending):{ENDC}")
        for job in jobs:
            print(f" Job {job['id']}: Profit=${job['p']}, Deadline={job['d']}")
        
        max_d = max(j['d'] for j in jobs)
        slots = [None] * max_d
        profit = 0
        
        print(f"\n {BLUE}Scheduling jobs (latest slot before deadline):{ENDC}\n")
        
        for job in jobs:
            print(f" {BOLD}Job {job['id']}:{ENDC} Profit=${job['p']}, Deadline={job['d']}")
            scheduled = False
            for j in range(min(max_d, job['d']) - 1, -1, -1):
                if slots[j] is None:
                    slots[j] = job['id']
                    profit += job['p']
                    print(f" {GREEN}→ Scheduled in slot {j+1} (before deadline)${ENDC}")
                    scheduled = True
                    break
            if not scheduled:
                print(f" {FAIL}✗ No slot available${ENDC}")
            print()
        
        final_sequence = [s for s in slots if s]
        print(f" {CYAN}Final Sequence: {final_sequence}${ENDC}")
        print(f" {CYAN}Total Profit: ${profit}${ENDC}")
        typewriter(f"{GREEN}Final Sequence: {final_sequence} | Total Profit: {profit}{ENDC}", color=GREEN)
    except ValueError as e:
        print(f"{FAIL}Error: {e}{ENDC}")

def huffman_coding():
    print_note("Huffman Coding", "Merge lowest frequency nodes.")
    print(f"\n {BOLD}Greedy Algorithm:{ENDC}")
    print(f" {CYAN}1. Calculate frequency of each character${ENDC}")
    print(f" {CYAN}2. Repeat: extract two nodes with smallest frequency${ENDC}")
    print(f" {CYAN}3. Create parent node, assign 0 (left) and 1 (right)${ENDC}")
    print(f" {CYAN}4. Continue until one node remains (root)${ENDC}")
    print(f" {YELLOW}Approach: Always merge two lowest frequencies${ENDC}\n")
    try:
        text = input("Enter string to encode: ")
        if not text: raise ValueError("String cannot be empty.")
        freq = {c: text.count(c) for c in set(text)}
        
        print(f"\n {BLUE}Character frequencies:{ENDC}")
        for c in sorted(freq):
            print(f" '{c}': {freq[c]} times")
        
        if len(freq) < 2:
            typewriter(f"{YELLOW}Warning: Only one unique character. Code is '0'.{ENDC}", color=YELLOW)
            print(f" '{text[0]}': 0")
            return
        
        heap = [[f, [c, ""]] for c, f in freq.items()]
        heapq.heapify(heap)
        
        print(f"\n {BLUE}Building Huffman tree:{ENDC}\n")
        step = 0
        
        while len(heap) > 1:
            step += 1
            lo = heapq.heappop(heap)
            hi = heapq.heappop(heap)
            
            print(f" {BOLD}Step {step}:{ENDC}")
            print(f" {YELLOW}Extract lowest: freq={lo[0]} and freq={hi[0]}${ENDC}")
            
            for p in lo[1:]: 
                p[1] = '0' + p[1]
            for p in hi[1:]: 
                p[1] = '1' + p[1]
            
            merged = [lo[0]+hi[0]] + lo[1:] + hi[1:]
            heapq.heappush(heap, merged)
            
            print(f" {GREEN}→ Merge: new node with freq={merged[0]}${ENDC}\n")
        
        codes = dict(heapq.heappop(heap)[1:])
        
        print(f" {CYAN}Final Huffman Codes:{ENDC}")
        total_bits = 0
        for c in sorted(codes):
            code_len = len(codes[c])
            bits = code_len * freq[c]
            total_bits += bits
            print(f" '{c}': {codes[c]} (length={code_len}, appears {freq[c]}x = {bits} bits)")
        
        print(f"\n {CYAN}Total bits needed: {total_bits}${ENDC}")
        typewriter(f"{GREEN}Huffman Result:{ENDC}", color=GREEN)
        for c in sorted(codes): 
            print(f" '{c}': {codes[c]}")
    except Exception as e:
        print(f"{FAIL}Error: {e}{ENDC}")

# ═════════════════════════════════════════════════════════════════
# GREEDY GRAPH ALGORITHMS
# ═════════════════════════════════════════════════════════════════

def kruskal(nodes, edges):
    """Kruskal's algorithm with visualization"""
    sorted_edges = sorted(edges, key=lambda x: x[2])
    parent = {n: n for n in nodes}
    
    def find(i):
        if parent[i] == i: return i
        return find(parent[i])

    def union(i, j):
        root_i = find(i); root_j = find(j)
        parent[root_i] = root_j

    mst = []; total_cost = 0
    for edge in sorted_edges:
        draw_graph_state("KRUSKAL'S ALGORITHM", sorted_edges, mst, current_edge=edge)
        time.sleep(1)
        
        u, v, w = edge
        if find(u) != find(v):
            mst.append(edge); total_cost += w
            union(u, v)
            print(f"{GREEN}Accepted: Connects different components!{ENDC}")
        else:
            print(f"{FAIL}Rejected: Would create a cycle!{ENDC}")
        time.sleep(1)
        
    draw_graph_state("KRUSKAL'S ALGORITHM - COMPLETE", sorted_edges, mst, extra_info=f"{GREEN}Total MST Weight: {total_cost}{ENDC}")

def boruvka(nodes, edges):
    """Boruvka's algorithm with visualization"""
    parent = {n: n for n in nodes}
    def find(i):
        if parent[i] == i: return i
        return find(parent[i])
    def union(i, j):
        parent[find(i)] = find(j)

    mst = []; total_cost = 0
    num_components = len(nodes)
    
    while num_components > 1:
        cheapest = {n: None for n in nodes}
        for u, v, w in edges:
            set_u = find(u); set_v = find(v)
            if set_u != set_v:
                if cheapest[set_u] is None or cheapest[set_u][2] > w: cheapest[set_u] = (u, v, w)
                if cheapest[set_v] is None or cheapest[set_v][2] > w: cheapest[set_v] = (u, v, w)

        added_this_round = False
        for node in nodes:
            edge = cheapest[node]
            if edge:
                u, v, w = edge
                set_u = find(u); set_v = find(v)
                if set_u != set_v:
                    draw_graph_state("BORUVKA'S ALGORITHM", edges, mst, current_edge=edge, extra_info=f"Merging components...")
                    time.sleep(1.2)
                    mst.append(edge); total_cost += w
                    union(set_u, set_v)
                    num_components -= 1
                    added_this_round = True
        
        if not added_this_round: break 
        
    draw_graph_state("BORUVKA'S ALGORITHM - COMPLETE", edges, mst, extra_info=f"{GREEN}Total MST Weight: {total_cost}{ENDC}")

def prims(nodes, edges, adj):
    """Prim's algorithm with visualization"""
    start = input(f"\nEnter Start Node {nodes}: ").upper()
    if start not in nodes:
        print(f"{FAIL}Node not found!{ENDC}"); return
        
    visited = {start}
    mst = []; total_cost = 0
    
    while len(visited) < len(nodes):
        possible_edges = []
        for u in visited:
            for v, w in adj[u].items():
                if v not in visited:
                    possible_edges.append((u, v, w))
                    
        if not possible_edges:
            print(f"{FAIL}Graph is disconnected! Cannot complete MST.{ENDC}")
            break
            
        possible_edges.sort(key=lambda x: x[2])
        cheapest_edge = possible_edges[0]
        
        draw_graph_state("PRIM'S ALGORITHM", edges, mst, current_edge=cheapest_edge, extra_info=f"Tree Nodes: {visited}")
        time.sleep(1.2)
        
        mst.append(cheapest_edge)
        total_cost += cheapest_edge[2]
        visited.add(cheapest_edge[1])
        print(f"{GREEN}Added {cheapest_edge[1]} to the tree!{ENDC}")
        time.sleep(1)

    draw_graph_state("PRIM'S ALGORITHM - COMPLETE", edges, mst, extra_info=f"{GREEN}Total MST Weight: {total_cost}{ENDC}")

def dials(nodes, edges, adj):
    """Dial's algorithm for shortest paths"""
    start_node = input(f"\nEnter Start Node {nodes}: ").upper()
    if start_node not in nodes:
        print(f"{FAIL}Node not found!{ENDC}"); return
        
    max_weight = max((w for _, _, w in edges), default=0)
    max_dist = max_weight * (len(nodes) - 1)
    
    buckets = [[] for _ in range(max_dist + 1)]
    buckets[0].append(start_node)
    
    distances = {n: float('inf') for n in nodes}
    distances[start_node] = 0
    
    idx = 0
    while idx <= max_dist:
        while buckets[idx]:
            u = buckets[idx].pop(0)
            
            clear_screen()
            print(f"{BOLD}{CYAN}--- DIAL'S ALGORITHM ---{ENDC}")
            print(f"Bucket Index: {YELLOW}{idx}{ENDC} | Node: {GREEN}{u}{ENDC}\n")
            print(f"Distances: {distances}")
            time.sleep(1)
            
            for v, weight in adj[u].items():
                curr_dist = distances[v]
                new_dist = distances[u] + weight
                
                if new_dist < curr_dist:
                    distances[v] = new_dist
                    buckets[new_dist].append(v)
                    if curr_dist != float('inf') and v in buckets[curr_dist]:
                        buckets[curr_dist].remove(v)
                    print(f"{YELLOW}Moved {v} to bucket {new_dist}{ENDC}")
                    time.sleep(0.8)
        idx += 1
        
    clear_screen()
    print(f"{BOLD}{GREEN}DIAL'S ALGORITHM COMPLETE!{ENDC}")
    print(f"Final Distances from {start_node}:")
    for n, d in distances.items(): print(f"{n}: {d}")

def dijkstra(nodes, adj):
    """Dijkstra's algorithm for shortest paths"""
    start_node = input(f"\nEnter Start Node {nodes}: ").upper()
    if start_node not in nodes:
        print(f"{FAIL}Node not found!{ENDC}"); return
        
    distances = {n: float('inf') for n in nodes}
    distances[start_node] = 0
    visited = set()
    
    while len(visited) < len(nodes):
        current_node = min((n for n in nodes if n not in visited), key=lambda n: distances[n], default=None)
        if current_node is None or distances[current_node] == float('inf'): break
        
        visited.add(current_node)
        
        clear_screen()
        print(f"{BOLD}{CYAN}--- DIJKSTRA'S ALGORITHM ---{ENDC}")
        print(f"Start Node: {start_node} | Checking: {YELLOW}{current_node}{ENDC}\n")
        
        print(f"{BOLD}{'Node':<10} {'Distance from Start'}{ENDC}")
        print("-" * 30)
        for n in nodes:
            d_str = "INF" if distances[n] == float('inf') else str(distances[n])
            color = GREEN if n in visited else ENDC
            print(f"{color}{n:<10} {d_str}{ENDC}")
            
        time.sleep(1.2)
        
        for neighbor, weight in adj[current_node].items():
            if distances[current_node] + weight < distances[neighbor]:
                distances[neighbor] = distances[current_node] + weight
                print(f"{YELLOW}Updating distance to {neighbor}: {distances[neighbor]}{ENDC}")
                time.sleep(0.8)

# ═════════════════════════════════════════════════════════════════
# GREEDY GRAPH WRAPPER FUNCTIONS
# ═════════════════════════════════════════════════════════════════

def kruskals():
    """Wrapper for Kruskal's algorithm"""
    nodes, edges, adj = build_custom_graph()
    kruskal(nodes, edges)

def boruvkas():
    """Wrapper for Boruvka's algorithm"""
    nodes, edges, adj = build_custom_graph()
    boruvka(nodes, edges)

def prims_wrapper():
    """Wrapper for Prim's algorithm"""
    nodes, edges, adj = build_custom_graph()
    prims(nodes, edges, adj)

def dials_wrapper():
    """Wrapper for Dial's algorithm"""
    nodes, edges, adj = build_custom_graph()
    dials(nodes, edges, adj)

def dijkstras():
    """Wrapper for Dijkstra's algorithm"""
    nodes, edges, adj = build_custom_graph()
    dijkstra(nodes, adj)

# ═════════════════════════════════════════════════════════════════
# INTERPOLATION ALGORITHMS
# ═════════════════════════════════════════════════════════════════

def linear_interpolation_algo():
    """Linear Interpolation between data points"""
    print_note("LINEAR INTERPOLATION", "Estimates values using straight lines between points.")
    print(f"\n {BOLD}Interpolation Formula:{ENDC}")
    print(f" {CYAN}y = y₀ + (x - x₀) × (y₁ - y₀) / (x₁ - x₀)${ENDC}")
    print(f" {YELLOW}Derivation: Uses slope between two points${ENDC}\n")
    
    try:
        print(f" {BLUE}Enter data points (format: x₁ y₁ x₂ y₂ ... xₙ yₙ)${ENDC}")
        raw = input(" > Data points: ")
        values = list(map(float, raw.split()))
        if len(values) < 4 or len(values) % 2 != 0:
            raise ValueError("Need at least 2 points (4 values), in pairs of x,y")
        
        x_data = [values[i] for i in range(0, len(values), 2)]
        y_data = [values[i] for i in range(1, len(values), 2)]
        
        print(f"\n {GREEN}Data Points Loaded:{ENDC}")
        for i, (x, y) in enumerate(zip(x_data, y_data)):
            print(f" Point {i}: ({x}, {y})")
        
        target_x = float(input(f"\n {YELLOW}Enter x value to interpolate: {ENDC}"))
        
        # Find enclosing points
        if target_x < x_data[0] or target_x > x_data[-1]:
            raise ValueError(f"Target x={target_x} is outside data range [{x_data[0]}, {x_data[-1]}]")
        
        # Find interval using binary search
        idx = 0
        for i in range(len(x_data) - 1):
            if x_data[i] <= target_x <= x_data[i+1]:
                idx = i
                break
        
        x0, y0 = x_data[idx], y_data[idx]
        x1, y1 = x_data[idx+1], y_data[idx+1]
        
        print(f"\n {BOLD}LINEAR INTERPOLATION CALCULATION${ENDC}")
        print(f"{HEADER}{'─'*50}{ENDC}")
        print(f" {CYAN}Given interval: ({x0}, {y0}) to ({x1}, {y1})${ENDC}")
        print(f" {CYAN}Target x: {target_x}${ENDC}\n")
        
        # Step-by-step
        print(f" {BOLD}Step 1: Calculate slope${ENDC}")
        slope = (y1 - y0) / (x1 - x0)
        print(f" {CYAN}m = (y₁ - y₀) / (x₁ - x₀)${ENDC}")
        print(f" {CYAN}m = ({y1} - {y0}) / ({x1} - {x0})${ENDC}")
        print(f" {CYAN}m = {y1 - y0} / {x1 - x0} = {YELLOW}{slope:.6f}${ENDC}\n")
        time.sleep(0.5)
        
        print(f" {BOLD}Step 2: Calculate horizontal distance${ENDC}")
        delta_x = target_x - x0
        print(f" {CYAN}Δx = x - x₀ = {target_x} - {x0} = {YELLOW}{delta_x:.6f}${ENDC}\n")
        time.sleep(0.5)
        
        print(f" {BOLD}Step 3: Apply formula${ENDC}")
        result = y0 + (target_x - x0) * (y1 - y0) / (x1 - x0)
        print(f" {CYAN}y = y₀ + Δx × m${ENDC}")
        print(f" {CYAN}y = {y0} + {delta_x:.6f} × {slope:.6f}${ENDC}")
        print(f" {CYAN}y = {y0} + {delta_x * slope:.6f}${ENDC}")
        print(f" {GREEN}y = {YELLOW}{result:.6f}${ENDC}\n")
        
        print(f"{HEADER}{'─'*50}{ENDC}")
        typewriter(f" [+] At x={target_x}: y≈{result:.6f}", color=GREEN)
        
    except ValueError as e:
        print(f" {FAIL}Error: {e}${ENDC}")

def lagrange_interpolation_algo():
    """Lagrange Polynomial Interpolation"""
    print_note("LAGRANGE INTERPOLATION", "Constructs polynomial passing through all points.")
    print(f"\n {BOLD}Lagrange Formula:{ENDC}")
    print(f" {CYAN}P(x) = Σ yᵢ × Lᵢ(x)${ENDC}")
    print(f" {CYAN}where Lᵢ(x) = ∏(x - xⱼ)/(xᵢ - xⱼ), j≠i${ENDC}")
    print(f" {YELLOW}Polynomial degree = n-1 (n = number of points)${ENDC}\n")
    
    try:
        print(f" {BLUE}Enter data points (format: x₁ y₁ x₂ y₂ ... xₙ yₙ)${ENDC}")
        raw = input(" > Data points: ")
        values = list(map(float, raw.split()))
        if len(values) < 4 or len(values) % 2 != 0:
            raise ValueError("Need at least 2 points, in pairs of x,y")
        
        x_data = [values[i] for i in range(0, len(values), 2)]
        y_data = [values[i] for i in range(1, len(values), 2)]
        print(f"{HEADER}{'─'*50}{ENDC}")
        print(f" {CYAN}Target x: {target_x}${ENDC}\n")
        
        print(f" {BOLD}Step 1: Calculate Lagrange Basis Polynomials${ENDC}")
        basis_values = []
        for i in range(len(x_data)):
            L_i = lagrange_basis(target_x, i)
            basis_values.append(L_i)
            print(f" {CYAN}L_{i}({target_x}) = {YELLOW}{L_i:.6f}${ENDC}")
        
        time.sleep(0.5)
        print(f"\n {BOLD}Step 2: Apply Weighted Sum${ENDC}")
        result = 0
        for i in range(len(x_data)):
            term = y_data[i] * basis_values[i]
            result += term
            print(f" {CYAN}y_{i} × L_{i} = {y_data[i]} × {basis_values[i]:.6f} = {YELLOW}{term:.6f}${ENDC}")
        
        time.sleep(0.5)
        print(f"\n {CYAN}P({target_x}) = Σ (y_i × L_i(x))${ENDC}")
        print(f" {GREEN}P({target_x}) = {YELLOW}{result:.6f}${ENDC}\n")
        
        print(f"{HEADER}{'─'*50}{ENDC}")
        typewriter(f" [+] Polynomial value at x={target_x}: {result:.6f}", color=GREEN)
        
    except ValueError as e:
        print(f" {FAIL}Error: {e}${ENDC}")

def newton_divided_differences():
    """Newton's Divided Differences Interpolation"""
    print_note("NEWTON DIVIDED DIFFERENCES", "Constructs polynomial with divided difference table.")
    print(f"\n {BOLD}Newton Formula:{ENDC}")
    print(f" {CYAN}P(x) = f[x₀] + f[x₀,x₁](x-x₀) + f[x₀,x₁,x₂](x-x₀)(x-x₁) + ...${ENDC}")
    print(f" {CYAN}Divided Difference: f[x₀,x₁,...,xₙ] = difference quotient${ENDC}")
    print(f" {YELLOW}More efficient than Lagrange for sequentially added data${ENDC}\n")
    
    try:
        print(f" {BLUE}Enter data points (format: x₁ y₁ x₂ y₂ ... xₙ yₙ)${ENDC}")
        raw = input(" > Data points: ")
        values = list(map(float, raw.split()))
        if len(values) < 4 or len(values) % 2 != 0:
            raise ValueError("Need at least 2 points")
        
        x_data = [values[i] for i in range(0, len(values), 2)]
        y_data = [values[i] for i in range(1, len(values), 2)]
        
        print(f"\n {GREEN}Data Points Loaded:{ENDC}")
        for i, (x, y) in enumerate(zip(x_data, y_data)):
            print(f" Point {i}: ({x}, {y})")
        
        target_x = float(input(f"\n {YELLOW}Enter x value to interpolate: {ENDC}"))
        
        # Build divided difference table using lists
        n = len(x_data)
        dd = [[0.0] * n for _ in range(n)]
        for i in range(n):
            dd[i][0] = y_data[i]
        
        print(f"\n {BOLD}DIVIDED DIFFERENCE TABLE${ENDC}")
        print(f"{HEADER}{'─'*60}{ENDC}")
        
        for i in range(1, n):
            for j in range(n - i):
                dd[j][i] = (dd[j+1][i-1] - dd[j][i-1]) / (x_data[j+i] - x_data[j])
        
        print(f" {'x':<8} {'f(x)':<12} ", end="")
        for i in range(1, n):
            print(f"{'Order '+str(i):<15} ", end="")
        print()
        print(f"{HEADER}{'─'*60}{ENDC}")
        
        for i in range(n):
            print(f" {x_data[i]:<8.2f} {dd[i][0]:<12.6f} ", end="")
            for j in range(1, n-i):
                print(f"{dd[i][j]:<15.6f} ", end="")
            print()
        
        time.sleep(0.5)
        print(f"\n {BOLD}Applying Newton's Formula at x={target_x}${ENDC}")
        result = dd[0][0]
        product = 1.0
        
        for i in range(1, n):
            product *= (target_x - x_data[i-1])
            term = dd[0][i] * product
            result += term
            print(f" {CYAN}Term {i}: {dd[0][i]:.6f} × {product:.6f} = {YELLOW}{term:.6f}${ENDC}")
            time.sleep(0.3)
        
        print(f"\n {CYAN}Final Result = {GREEN}{result:.6f}${ENDC}\n")
        print(f"{HEADER}{'─'*60}{ENDC}")
        typewriter(f" [+] At x={target_x}: y≈{result:.6f}", color=GREEN)
        
    except ValueError as e:
        print(f" {FAIL}Error: {e}${ENDC}")

def cubic_spline_interpolation_algo():
    """Cubic Spline Interpolation"""
    print_note("CUBIC SPLINE INTERPOLATION", "Smooth curves using piecewise cubic polynomials.")
    print(f"\n {BOLD}Spline Formula (per interval):{ENDC}")
    print(f" {CYAN}S_i(x) = a_i + b_i(x-x_i) + c_i(x-x_i)² + d_i(x-x_i)³${ENDC}")
    print(f" {CYAN}Conditions: Continuity of f, f', f''${ENDC}")
    print(f" {YELLOW}Produces smooth, natural-looking curves${ENDC}\n")
    
    try:
        print(f" {BLUE}Enter data points (format: x₁ y₁ x₂ y₂ ... xₙ yₙ)${ENDC}")
        raw = input(" > Data points: ")
        values = list(map(float, raw.split()))
        if len(values) < 6 or len(values) % 2 != 0:
            raise ValueError("Need at least 3 points for cubic spline")
        
        x_data = [values[i] for i in range(0, len(values), 2)]
        y_data = [values[i] for i in range(1, len(values), 2)]
        
        # Sort by x
        pairs = sorted(zip(x_data, y_data))
        x_data = [p[0] for p in pairs]
        y_data = [p[1] for p in pairs]
        
        print(f"\n {GREEN}Data Points (sorted by x):{ENDC}")
        for i, (x, y) in enumerate(zip(x_data, y_data)):
            print(f" Point {i}: ({x}, {y})")
        
        target_x = float(input(f"\n {YELLOW}Enter x value to interpolate: {ENDC}"))
        
        if target_x < x_data[0] or target_x > x_data[-1]:
            raise ValueError(f"Target outside range [{x_data[0]}, {x_data[-1]}]")
        
        n = len(x_data)
        h = [x_data[i+1] - x_data[i] for i in range(n-1)]
        alpha = [0] * n
        
        # Build system for second derivatives
        for i in range(1, n-1):
            alpha[i] = 3/h[i] * (y_data[i+1] - y_data[i]) - 3/h[i-1] * (y_data[i] - y_data[i-1])
        
        # Solve tridiagonal system
        l = [1.0] * n
        mu = [0.0] * n
        z = [0.0] * n
        
        for i in range(1, n-1):
            l[i] = 2 * (h[i-1] + h[i]) - h[i-1] * mu[i-1]
            mu[i] = h[i] / l[i]
            z[i] = (alpha[i] - h[i-1] * z[i-1]) / l[i]
        
        c = [0.0] * n
        b = [0.0] * (n-1)
        d = [0.0] * (n-1)
        
        for j in range(n-2, -1, -1):
            c[j] = z[j] - mu[j] * c[j+1]
            b[j] = (y_data[j+1] - y_data[j])/h[j] - h[j]*(c[j+1] + 2*c[j])/3
            d[j] = (c[j+1] - c[j])/(3*h[j])
        
        # Find interval and evaluate
        idx = 0
        for i in range(n-1):
            if x_data[i] <= target_x <= x_data[i+1]:
                idx = i
                break
        
        dx = target_x - x_data[idx]
        result = y_data[idx] + b[idx]*dx + c[idx]*dx**2 + d[idx]*dx**3
        
        print(f"\n {BOLD}CUBIC SPLINE CALCULATION${ENDC}")
        print(f"{HEADER}{'─'*50}{ENDC}")
        print(f" {CYAN}Target x: {target_x}${ENDC}")
        print(f" {CYAN}Interval: [{x_data[idx]}, {x_data[idx+1]}]${ENDC}\n")
        
        print(f" {BOLD}Step 1: Spline Formula${ENDC}")
        print(f" {CYAN}S(x) = a + b(x-x_i) + c(x-x_i)² + d(x-x_i)³${ENDC}\n")
        
        print(f" {BOLD}Step 2: Coefficients${ENDC}")
        print(f" {CYAN}a = {y_data[idx]:.6f}${ENDC}")
        print(f" {CYAN}b = {b[idx]:.6f}${ENDC}")
        print(f" {CYAN}c = {c[idx]:.6f}${ENDC}")
        print(f" {CYAN}d = {d[idx]:.6f}${ENDC}")
        print(f" {CYAN}dx = {dx:.6f}\n${ENDC}")
        
        term1 = y_data[idx]
        term2 = b[idx] * dx
        term3 = c[idx] * dx**2
        term4 = d[idx] * dx**3
        
        print(f" {BOLD}Step 3: Evaluate${ENDC}")
        print(f" {CYAN}S({target_x}) = {term1:.6f} + {term2:.6f} + {term3:.6f} + {term4:.6f}${ENDC}")
        print(f" {GREEN}S({target_x}) = {YELLOW}{result:.6f}${ENDC}\n")
        
        print(f"{HEADER}{'─'*50}{ENDC}")
        typewriter(f" [+] Spline value at x={target_x}: {result:.6f}", color=GREEN)
        
    except ValueError as e:
        print(f" {FAIL}Error: {e}${ENDC}")

# ═════════════════════════════════════════════════════════════════
# MAIN MENU
# ═════════════════════════════════════════════════════════════════

def main():
    while True:
        clear_screen()
        print(f"\n{BOLD}{CYAN}Welcome to Algorithm Master{ENDC}")
        print(f"{YELLOW}Choose a category and algorithm:{ENDC}\n")
        
        print(f"{HEADER}SORTING ALGORITHMS{ENDC}")
        print("  [1] Bubble Sort (O(n²))")
        print("  [2] Selection Sort (O(n²))")
        print("  [3] Insertion Sort (O(n²))")
        print("  [4] Merge Sort (O(n log n))")
        print("  [5] Quick Sort (O(n log n) avg)")
        print("  [6] Heap Sort (O(n log n))")
        print("  (Order selected inside algorithm)")
        print()
        
        print(f"{HEADER}SEARCHING ALGORITHMS{ENDC}")
        print("  [7] Linear Search (O(n))")
        print("  [8] Binary Search (O(log n))")
        print("  [9] Interpolation Search (O(log log n) optimal)")
        print("  [10] Jump Search (O(√n))")
        print("  [11] Exponential Search (O(log n))")
        print("  [12] Ternary Search (O(log₃ n))")
        print()
        
        print(f"{HEADER}GREEDY STANDARD{ENDC}")
        print("  [13] Fractional Knapsack Problem")
        print("  [14] Activity Selection Problem")
        print("  [15] Egyptian Fraction Representation")
        print("  [16] Traveling Salesman Problem (Greedy)")
        print("  [17] Job Sequencing with Deadlines")
        print("  [18] Huffman Coding (Data Compression)")
        print()
        
        print(f"{HEADER}GREEDY GRAPHS{ENDC}")
        print("  [19] Kruskal's Algorithm (MST)")
        print("  [20] Boruvka's Algorithm (MST)")
        print("  [21] Prim's Algorithm (MST)")
        print("  [22] Dial's Algorithm (SSSP)")
        print("  [23] Dijkstra's Algorithm (SSSP)")
        print()
        
        print(f"{HEADER}INTERPOLATION METHODS{ENDC}")
        print("  [24] Linear Interpolation (O(log n))")
        print("  [25] Lagrange Polynomial Interpolation (O(n²))")
        print("  [26] Newton's Divided Differences (O(n²))")
        print("  [27] Cubic Spline Interpolation (O(n))")
        print()
        
        print("[0] EXIT SYSTEM")
        print()
        
        choice = input(f"{YELLOW}Enter algorithm number (0-27): {ENDC}").strip()
        
        if choice == '1':
            bubble_sort()
        elif choice == '2':
            selection_sort()
        elif choice == '3':
            insertion_sort()
        elif choice == '4':
            merge_sort()
        elif choice == '5':
            quick_sort()
        elif choice == '6':
            heap_sort()
        elif choice == '7':
            linear_search()
        elif choice == '8':
            binary_search()
        elif choice == '9':
            interpolation_search()
        elif choice == '10':
            jump_search()
        elif choice == '11':
            exponential_search()
        elif choice == '12':
            ternary_search()
        elif choice == '13':
            fractional_knapsack()
        elif choice == '14':
            activity_selection()
        elif choice == '15':
            egyptian_fraction()
        elif choice == '16':
            traveling_salesman()
        elif choice == '17':
            job_sequencing()
        elif choice == '18':
            huffman_coding()
        elif choice == '19':
            kruskals()
        elif choice == '20':
            boruvkas()
        elif choice == '21':
            prims_wrapper()
        elif choice == '22':
            dials_wrapper()
        elif choice == '23':
            dijkstras()
        elif choice == '24':
            linear_interpolation_algo()
        elif choice == '25':
            lagrange_interpolation_algo()
        elif choice == '26':
            newton_divided_differences()
        elif choice == '27':
            cubic_spline_interpolation_algo()
        elif choice == '0':
            clear_screen()
            typewriter(f"{BOLD}{YELLOW}Thank you for using Algorithm Master! Goodbye! 👋{ENDC}", 0.01)
            break
        else:
            typewriter(f"{FAIL}❌ Invalid choice. Please enter 0-27.{ENDC}", color=FAIL)
            time.sleep(1)
        
        input(f"\n{BOLD}Press Enter to return to menu...{ENDC}")

if __name__ == "__main__":
    main()
