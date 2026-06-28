import heapq
import math
from collections import defaultdict, deque

# Utility functions
def print_array(arr, step=""):
    print(f"{step}: {arr}")

def get_user_array():
    arr = list(map(int, input("Enter array elements separated by space: ").split()))
    return arr



# Sorting Algorithms
def bubble_sort(arr, ascending=True):
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n-i-1):
            if (arr[j] > arr[j+1]) if ascending else (arr[j] < arr[j+1]):
                arr[j], arr[j+1] = arr[j+1], arr[j]
                swapped = True
        print_array(arr, f"Pass {i+1}")
        if not swapped:
            break
    return arr

def insertion_sort(arr, ascending=True):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i-1
        while j >= 0 and ((arr[j] > key) if ascending else (arr[j] < key)):
            arr[j+1] = arr[j]
            j -= 1
        arr[j+1] = key
        print_array(arr, f"After inserting {key}")
    return arr

def selection_sort(arr, ascending=True):
    for i in range(len(arr)):
        extreme_idx = i
        for j in range(i+1, len(arr)):
            if (arr[j] < arr[extreme_idx]) if ascending else (arr[j] > arr[extreme_idx]):
                extreme_idx = j
        arr[i], arr[extreme_idx] = arr[extreme_idx], arr[i]
        print_array(arr, f"After selecting for position {i}")
    return arr

def merge_sort(arr, ascending=True):
    if len(arr) > 1:
        mid = len(arr)//2
        L = arr[:mid]
        R = arr[mid:]
        merge_sort(L, ascending)
        merge_sort(R, ascending)
        i = j = k = 0
        while i < len(L) and j < len(R):
            if (L[i] < R[j]) if ascending else (L[i] > R[j]):
                arr[k] = L[i]
                i += 1
            else:
                arr[k] = R[j]
                j += 1
            k += 1
        while i < len(L):
            arr[k] = L[i]
            i += 1
            k += 1
        while j < len(R):
            arr[k] = R[j]
            j += 1
            k += 1
        print_array(arr, "Merge step")
    return arr

def quick_sort(arr, ascending=True):
    def partition(low, high):
        pivot = arr[high]
        i = low - 1
        for j in range(low, high):
            if (arr[j] < pivot) if ascending else (arr[j] > pivot):
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
        arr[i+1], arr[high] = arr[high], arr[i+1]
        print_array(arr, f"After partitioning with pivot {pivot}")
        return i+1

    def quick_sort_helper(low, high):
        if low < high:
            pi = partition(low, high)
            quick_sort_helper(low, pi-1)
            quick_sort_helper(pi+1, high)

    quick_sort_helper(0, len(arr)-1)
    return arr

def heap_sort(arr, ascending=True):
    def heapify(n, i):
        extreme = i
        l = 2*i + 1
        r = 2*i + 2
        if l < n and ((arr[l] > arr[extreme]) if ascending else (arr[l] < arr[extreme])):
            extreme = l
        if r < n and ((arr[r] > arr[extreme]) if ascending else (arr[r] < arr[extreme])):
            extreme = r
        if extreme != i:
            arr[i], arr[extreme] = arr[extreme], arr[i]
            heapify(n, extreme)

    n = len(arr)
    for i in range(n//2 - 1, -1, -1):
        heapify(n, i)
    for i in range(n-1, 0, -1):
        arr[i], arr[0] = arr[0], arr[i]
        heapify(i, 0)
        print_array(arr, f"After extracting max/min")
    return arr

# Searching Algorithms
def linear_search(arr, target):
    for i, val in enumerate(arr):
        print(f"Checking index {i}: {val}")
        if val == target:
            return i
    return -1

def binary_search(arr, target):
    low, high = 0, len(arr)-1
    while low <= high:
        mid = (low + high) // 2
        print(f"Checking mid {mid}: {arr[mid]}")
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    return -1

def interpolation_search(arr, target):
    low, high = 0, len(arr)-1
    while low <= high and target >= arr[low] and target <= arr[high]:
        if low == high:
            if arr[low] == target:
                return low
            return -1
        pos = low + int(((float(high - low) / (arr[high] - arr[low])) * (target - arr[low])))
        print(f"Checking pos {pos}: {arr[pos]}")
        if arr[pos] == target:
            return pos
        if arr[pos] < target:
            low = pos + 1
        else:
            high = pos - 1
    return -1

def jump_search(arr, target):
    n = len(arr)
    step = int(math.sqrt(n))
    prev = 0
    while arr[min(step, n)-1] < target:
        prev = step
        step += int(math.sqrt(n))
        if prev >= n:
            return -1
    for i in range(prev, min(step, n)):
        print(f"Checking index {i}: {arr[i]}")
        if arr[i] == target:
            return i
    return -1

def exponential_search(arr, target):
    if arr[0] == target:
        return 0
    i = 1
    while i < len(arr) and arr[i] <= target:
        print(f"Checking range up to {i}")
        i *= 2
    return binary_search(arr[:min(i, len(arr))], target)

# Main Menu
def main():
    while True:
        print("\nChoose category:")
        print("1. Sorting")
        print("2. Searching")
        print("3. Exit")
        choice = input("Enter choice: ")
        if choice == '1':
            arr = get_user_array()
            print("Choose sort: 1.Bubble 2.Insertion 3.Selection 4.Merge 5.Quick 6.Heap")
            sort_choice = input("Enter: ")
            asc = input("Ascending? (y/n): ").lower() == 'y'
            if sort_choice == '1':
                bubble_sort(arr.copy(), asc)
            elif sort_choice == '2':
                insertion_sort(arr.copy(), asc)
            elif sort_choice == '3':
                selection_sort(arr.copy(), asc)
            elif sort_choice == '4':
                merge_sort(arr.copy(), asc)
            elif sort_choice == '5':
                quick_sort(arr.copy(), asc)
            elif sort_choice == '6':
                heap_sort(arr.copy(), asc)
        elif choice == '2':
            arr = sorted(get_user_array())  # assume sorted for binary etc.
            target = int(input("Enter target: "))
            print("Choose search: 1.Linear 2.Binary 3.Interpolation 4.Jump 5.Exponential")
            search_choice = input("Enter: ")
            if search_choice == '1':
                idx = linear_search(arr, target)
            elif search_choice == '2':
                idx = binary_search(arr, target)
            elif search_choice == '3':
                idx = interpolation_search(arr, target)
            elif search_choice == '4':
                idx = jump_search(arr, target)
            elif search_choice == '5':
                idx = exponential_search(arr, target)
            print(f"Found at index: {idx}")
        elif choice == '3':
            break
        else:
            print("Invalid choice")

if __name__ == "__main__":
    main()