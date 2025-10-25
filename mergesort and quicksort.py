import random
import time
import tracemalloc
import matplotlib.pyplot as plt
import pandas as pd

# Constants definition for easy reference and management
RANDOM_NUMBER_MIN = 100000  # Minimum value for random number generation
RANDOM_NUMBER_MAX = 999999  # Maximum value for random number generation
DATASET_SIZES = [10000, 100000]  # Sizes of datasets to be used in sorting algorithms
DATASET_NAMES = ["Random", "Reversed"]  
MEMORY_UNIT = 1024  # Memory unit conversion factor from bytes to kilobytes
COLUMN_NAME = 'Algorithm'  
INDEX_NAME = 'Dataset'  

def merge_sort(arr):
# Performs merge sort on a given array and returns the number of comparisons made.
    comparisons = 0
    if len(arr) > 1:
        mid = len(arr) // 2
        left_half, right_half = arr[:mid], arr[mid:]

        # Recursively sort both halves and accumulate comparisons
        comparisons += merge_sort(left_half)
        comparisons += merge_sort(right_half)

        i = j = k = 0
        # Merge the sorted halves and count comparisons during merging
        while i < len(left_half) and j < len(right_half):
            comparisons += 1
            if left_half[i] < right_half[j]:
                arr[k] = left_half[i]
                i += 1
            else:
                arr[k] = right_half[j]
                j += 1
            k += 1

        # Copy remaining elements of left half, if any
        while i < len(left_half):
            arr[k] = left_half[i]
            i += 1
            k += 1
        # Copy remaining elements of right half, if any
        while j < len(right_half):
            arr[k] = right_half[j]
            j += 1
            k += 1
    return comparisons

def quick_sort_inplace(arr, low, high):
    # Helper function to perform quick sort on an array using the Lomuto partition scheme.
    def partition(arr, low, high):
        # Partitions the array around a pivot and returns the new index of the pivot.
        pivot = arr[high]  # Choose the last element as pivot
        i = low - 1
        comparisons = 0
        for j in range(low, high):
            comparisons += 1
            if arr[j] <= pivot:
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
        arr[i + 1], arr[high] = arr[high], arr[i + 1]
        return i + 1, comparisons

    comparisons = 0
    if low < high:
        # Partition the array and recursively sort the partitions
        pi, part_comps = partition(arr, low, high)
        comparisons += part_comps
        comparisons += quick_sort_inplace(arr, low, pi - 1)
        comparisons += quick_sort_inplace(arr, pi + 1, high)
    return comparisons

def generate_datasets():
# Generates datasets based on predefined sizes and types.
    datasets = {}
    for size in DATASET_SIZES:
        for name in DATASET_NAMES:
            dataset_name = f"{size} {name}"
            # Generate datasets either randomly or in reversed order

            datasets[dataset_name] = [random.randint(RANDOM_NUMBER_MIN, RANDOM_NUMBER_MAX) for _ in range(size)] if name == "Random" else list(reversed([random.randint(RANDOM_NUMBER_MIN, RANDOM_NUMBER_MAX) for _ in range(size)]))
    return datasets

def save_to_file(filename, results):
    # Saves sorted data and performance metrics to a file
    with open(filename, "w") as f:
        for name, data in results.items():
            f.write(f"{name}:\n{data}\n\n")

def store_performance_metrics():
 # Executes sorting algorithms on generated datasets and tracks their performance.
    
    datasets = generate_datasets()  # Generate datasets with predetermined sizes and types
    merge_sort_results, quick_sort_results = {}, {}  # Dictionaries to store the sorted data
    merge_sort_performance, quick_sort_performance = [], []  # Lists to store performance metrics
    results = []  # List to compile all performance data for DataFrame conversion

    for name, data in datasets.items():
        # Track performance for merge sort
        data_copy = data[:]  # Make a copy of the data to avoid the original dataset
        tracemalloc.start()  # Start memory tracing to measure the memory usage of the sorting process
        start_time = time.time()  # Record the start time of the sort
        merge_comparisons = merge_sort(data_copy[:])  # Perform merge sort and count comparisons
        merge_sort_time = (time.time() - start_time) * 1000  # Calculate elapsed time in milliseconds
        merge_memory = tracemalloc.get_traced_memory()[1] / MEMORY_UNIT  # Calculate memory used in kilobytes
        tracemalloc.stop()  # Stop memory tracing

        merge_sort_results[name] = data_copy  # Store sorted data
        merge_sort_performance.append({
            'Dataset': name, 
            'Time (ms)': merge_sort_time, 
            'Memory (KB)': merge_memory, 
            'Comparisons': merge_comparisons
        })

        # Track performance for quick sort
        data_copy = data[:]  # Duplicate the dataset again for quick sort
        tracemalloc.start()  # Start memory tracing again
        start_time = time.time()  # Record the start time of quick sort
        quick_comparisons = quick_sort_inplace(data_copy, 0, len(data_copy) - 1)  # Perform quick sort and count comparisons
        quick_sort_time = (time.time() - start_time) * 1000  # Calculate elapsed time in milliseconds
        quick_memory = tracemalloc.get_traced_memory()[1] / MEMORY_UNIT  # Calculate memory used in kilobytes
        tracemalloc.stop()  # Stop memory tracing

        quick_sort_results[name] = data_copy  # Store sorted data
        quick_sort_performance.append({
            'Dataset': name, 
            'Time (ms)': quick_sort_time, 
            'Memory (KB)': quick_memory, 
            'Comparisons': quick_comparisons
        })

        # Append collected data for both algorithms to results list for DataFrame construction
        results.append({
            'Dataset': name, 
            'Algorithm': 'Merge Sort', 
            'Time (ms)': merge_sort_time, 
            'Memory (KB)': merge_memory, 
            'Comparisons': merge_comparisons
        })
        results.append({
            'Dataset': name, 
            'Algorithm': 'QuickSort', 
            'Time (ms)': quick_sort_time, 
            'Memory (KB)': quick_memory, 
            'Comparisons': quick_comparisons
        })

    # Save all results to text files for further analysis or presentation
    save_to_file("MergeSort.txt", merge_sort_results)
    save_to_file("QuickSort.txt", quick_sort_results)
    save_to_file("MergeSort_Performance.txt", {name: performance for name, performance in zip(datasets.keys(), merge_sort_performance)})
    save_to_file("QuickSort_Performance.txt", {name: performance for name, performance in zip(datasets.keys(), quick_sort_performance)})

    return pd.DataFrame(results) # Return the data for the graph plotting

# Plotting performance metrics using matplotlib
def plot_performance_metrics(df):
    fig, axs = plt.subplots(3, 1, figsize=(10, 15))  # Create a subplot with 3 rows for different metrics

    # Plot execution time comparison
    df_time = df.pivot(index=INDEX_NAME, columns=COLUMN_NAME, values='Time (ms)')
    df_time.plot(kind='bar', ax=axs[0], title="Execution Time Comparison (ms)", color=['blue', 'green'])
    axs[0].set_ylabel('Time (ms)')  # Set y-axis label for time

    # Plot memory usage comparison
    df_memory = df.pivot(index=INDEX_NAME, columns=COLUMN_NAME, values='Memory (KB)')
    df_memory.plot(kind='bar', ax=axs[1], title="Memory Usage Comparison (KB)", color=['blue', 'green'])
    axs[1].set_ylabel('Memory (KB)')  # Set y-axis label for memory

    # Plot number of comparisons
    df_comparisons = df.pivot(index=INDEX_NAME, columns=COLUMN_NAME, values='Comparisons')
    df_comparisons.plot(kind='bar', ax=axs[2], title="Number of Comparisons Comparison", color=['blue', 'green'])
    axs[2].set_ylabel('Comparisons')  # Set y-axis label for comparisons

    plt.tight_layout()  # Adjust layout to prevent overlap and ensure clarity
    axs[0].tick_params(axis='x', rotation=0)  # Rotate x-axis labels for readability
    axs[1].tick_params(axis='x', rotation=0)
    axs[2].tick_params(axis='x', rotation=0)

    fig.savefig("sorting_performance_comparison.png")  # Save the plot as a PNG file
    print("Graph saved as 'sorting_performance_comparison.png'.")

# Main function to run all operations
def main():
    df = store_performance_metrics()  # Execute performance metric collection
    plot_performance_metrics(df)  # Plot and save performance metrics

main()  
