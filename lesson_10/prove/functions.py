"""
Course: CSE 351, week 10
File: functions.py
Author: Tristan Maughan

Instructions:

Depth First Search
https://www.youtube.com/watch?v=9RHO6jU--GU

Breadth First Search
https://www.youtube.com/watch?v=86g8jAQug04


Requesting a family from the server:
family_id = 6128784944
data = get_data_from_server(f'{TOP_API_URL}/family/{family_id}')

Example JSON returned from the server
{
    'id': 6128784944, 
    'husband_id': 2367673859,        # use with the Person API
    'wife_id': 2373686152,           # use with the Person API
    'children': [2380738417, 2185423094, 2192483455]    # use with the Person API
}

Requesting an individual from the server:
person_id = 2373686152
data = get_data_from_server(f'{TOP_API_URL}/person/{person_id}')

Example JSON returned from the server
{
    'id': 2373686152, 
    'name': 'Stella', 
    'birth': '9-3-1846', 
    'parent_id': 5428641880,   # use with the Family API
    'family_id': 6128784944    # use with the Family API
}


--------------------------------------------------------------------------------------
You will lose 10% if you don't detail your part 1 and part 2 code below

Describe how to speed up part 1

My function, as it is supposed to, uses recursion, running through husbands first until
it hits the final generation. Then it runs through one wife at a time on the way back
down, and on its way, recursively runs through the wifes' families as well. It takes
about 160 seconds without threads. To speed it up, I simply call the recursive function
with a thread any time it is called, creating a new thread. Each time a thread is created,
it is added to a list of threads. After the recursion finishes, all threads on the list
are joined. This method got the depth function to complete in about 8 seconds of run time
for 6 generations.

Describe how to speed up part 2

For the breadth-first section, my function uses a queue to feed an arbitrary amount of
threads new family IDs. These threads then process these IDs in the order that they come.
To make the process breadth-first, I had each thread use its given family_id to place,
first, the husband's parent ID and, second, the wife's parent ID. Beginning with the
starting family ID, the threads run through each generation, placing the next generation
onto the back of the queue. Using more threads, up to roughly the total number of families,
gradually speeds up run-time. Optimal run-time was around 6-7 seconds with roughly as many
threads as families for 6 generations.


Extra (Optional) 10% Bonus to speed up part 3

To do this, I simply limited the number of threads to 5 in the function used for part 2.

"""
from common import *
import queue
import threading
from concurrent.futures import ThreadPoolExecutor

# -----------------------------------------------------------------------------
def depth_fs_pedigree(family_id_1, tree: Tree):
    # KEEP this function even if you don't implement it
    # TODO - implement Depth first retrieval

    threads = []

    def thread_depth_recursor(family_id, tree: Tree):
        if get_data_from_server(f"{TOP_API_URL}/family/{family_id}") is None:
            return

        if not tree.does_family_exist(family_id):
            new_fam = Family(get_data_from_server(f"{TOP_API_URL}/family/{family_id}"))
            tree.add_family(new_fam)
            # print(f"New family added: husband: {new_fam.get_husband()}, wife: {new_fam.get_wife()}")

            hus = Person(get_data_from_server(f"{TOP_API_URL}/person/{new_fam.get_husband()}"))
            tree.add_person(hus)
            # depth_fs_pedigree(hus.get_parentid(), tree)
            hus_thread = threading.Thread(target=thread_depth_recursor, args=(hus.get_parentid(), tree))
            threads.append(hus_thread)
            hus_thread.start()


            wife = Person(get_data_from_server(f"{TOP_API_URL}/person/{new_fam.get_wife()}"))
            tree.add_person(wife)
            # depth_fs_pedigree(wife.get_parentid(), tree)
            wife_thread = threading.Thread(target=thread_depth_recursor, args=(wife.get_parentid(), tree))
            threads.append(wife_thread)
            wife_thread.start()

            if new_fam.children_count() > 0:
                for child in new_fam.get_children():
                    if not tree.does_person_exist(child):
                        new_child = Person(get_data_from_server(f"{TOP_API_URL}/person/{child}"))
                        tree.add_person(new_child)
    
    first_thread = threading.Thread(target=thread_depth_recursor, args=(family_id_1, tree))
    threads.append(first_thread)
    first_thread.start()

    for t in threads:
        t.join()

    # TODO - Printing out people and families that are retrieved from the server will help debugging

# -----------------------------------------------------------------------------
def breadth_fs_pedigree(family_id_1, tree: Tree, num_threads=65):
    # KEEP this function even if you don't implement it
    # TODO - implement breadth first retrieval
    # print("Breadth function start")

    fam_que = queue.Queue()
    families_remaining = get_data_from_server(f'{TOP_API_URL}/end')["families"]
    count_lock = threading.Lock()
    queue_lock = threading.Lock()


    NUM_THREADS = num_threads


    def inner_thread_function(que: queue.Queue, tree: Tree, count_lock: threading.Lock, queue_lock: threading.Lock):
        nonlocal families_remaining
        nonlocal NUM_THREADS
        thread_count = 0
        
        while True:
            new_fam_id = que.get()
            # print("family ID pulled from queue")

            if new_fam_id is None:
                return

            new_fam = Family(get_data_from_server(f"{TOP_API_URL}/family/{new_fam_id}"))
            tree.add_family(new_fam)
            # subtract 1 from families_remaining
            with count_lock:
                families_remaining -= 1

            hus = Person(get_data_from_server(f"{TOP_API_URL}/person/{new_fam.get_husband()}"))
            wife = Person(get_data_from_server(f"{TOP_API_URL}/person/{new_fam.get_wife()}"))
            
            
            hus_fam_id = hus.get_parentid()
            if hus_fam_id is not None:
                que.put(hus_fam_id)

            wife_fam_id = wife.get_parentid()
            if wife_fam_id is not None:
                que.put(wife_fam_id)


            tree.add_person(hus)
            tree.add_person(wife)
            if new_fam.children_count() > 0:
                for child in new_fam.get_children():
                    if not tree.does_person_exist(child):
                        new_child = Person(get_data_from_server(f"{TOP_API_URL}/person/{child}"))
                        tree.add_person(new_child)
            


            # Apply count_lock to families_remaining
            # Check families_remaining value
            # if value <= 0, place None on que for each thread
            with count_lock:
                if isinstance(families_remaining, int):
                    # print(families_remaining)
                    if families_remaining <= 0:
                        families_remaining = None
                        for _ in range(NUM_THREADS):
                            que.put(None)

    breadth_threads = [threading.Thread(target=inner_thread_function, args=(fam_que, tree, count_lock, queue_lock)) for _ in range(NUM_THREADS)]
    # print("Threads created")
    for t in breadth_threads:
        t.start()

    fam_que.put(family_id_1)
    # print("First family ID added to queue")

    for t in breadth_threads:
        t.join()

    # TODO - Printing out people and families that are retrieved from the server will help debugging

# -----------------------------------------------------------------------------
def breadth_fs_pedigree_limit5(family_id, tree):
    # KEEP this function even if you don't implement it
    # TODO - implement breadth first retrieval
    #      - Limit number of concurrent connections to the FS server to 5
    
    breadth_fs_pedigree(family_id, tree, num_threads=5)

    # TODO - Printing out people and families that are retrieved from the server will help debugging