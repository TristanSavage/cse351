""" 
Course: CSE 351
Lesson: L05 Team Activity
File:   team.py
Author: <Add name here>
Purpose: Find prime numbers

Instructions:

- Don't include any other Python packages or modules
- Review and follow the team activity instructions (team.md)
"""

from datetime import datetime, timedelta
import multiprocessing as mp
import random
from matplotlib.pylab import plt  # load plot library


# Include cse 351 common Python files
from cse351 import *

def is_prime(n):
    if n <= 3:
        return n > 1
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i ** 2 <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True

def worker_function(start, end, shared_numbers_processed, shared_prime_count):

    for i in range(int(start), int(end)):
        with shared_numbers_processed.get_lock():
            shared_numbers_processed.value += 1
        if is_prime(i):
            with shared_numbers_processed.get_lock():
                shared_prime_count.value += 1
            # print(i, end=', ', flush=True)
    # print(flush=True)

def main():
    log = Log(show_terminal=True)
    log.start_timer()

    xaxis_cpus = []
    yaxis_times = []

    for cpu_num in range(1,int((mp.cpu_count())/2) + 1):

        start_time = time.time()

        start = 10000000000
        range_count = 100000

        pool = mp.Pool(cpu_num)

        pool.map(is_prime, range(start, start + range_count))

        end_time = time.time()
        elapsed_time = end_time - start_time
        print(f"{cpu_num}, {elapsed_time:.2f}")
        xaxis_cpus.append(cpu_num)
        yaxis_times.append(elapsed_time)

    # create plot of results and also save it to a PNG file
    plt.plot(xaxis_cpus, yaxis_times)
    
    plt.title('Time VS CPUs')
    plt.xlabel('CPU Cores')
    plt.ylabel('Seconds')
    # plt.legend(loc='best')

    plt.tight_layout()
    plt.show()


if __name__ == '__main__':
    main()
