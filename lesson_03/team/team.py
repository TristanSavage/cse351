"""
Course: CSE 351 
Lesson: L03 team activity
File:   team.py
Author: <Add name here>

Purpose: Retrieve Star Wars details from a server

Instructions:

- This program requires that the server.py program be started in a terminal window.
- The program will retrieve the names of:
    - characters
    - planets
    - starships
    - vehicles
    - species

- the server will delay the request by 0.5 seconds

TODO
- Create a threaded function to make a call to the server where
  it retrieves data based on a URL.  The function should have a method
  called get_name() that returns the name of the character, planet, etc...
- The threaded function should only retrieve one URL.
- Create a queue that will be used between the main thread and the threaded functions

- Speed up this program as fast as you can by:
    - creating as many as you can
    - start them all
    - join them all

"""

from datetime import datetime, timedelta
import threading
from common import *
import queue

# Include cse 351 common Python files
from cse351 import *

# global
call_count = 0

class MyThread(threading.Thread):
    def __init__(self,url):
        self.url = url
        self.results = None
        threading.Thread.__init__(self)

    def get_name(self):
        item = get_data_from_server(self.url)
        return item['name']

    def run(self):
        self.results = self.get_name()


def fetch_urls(q, film6, kind):
    
    urls = film6[kind]
    print(kind)
    for url in urls:
        q.put(url)
        # print(f"Producer: Produced {url}")

    q.put(None)
        

def consumer(q):
    global call_count

    threads = []
    while True:
        url = q.get()
        if url is None:
            break

        call_count += 1
        data = get_data_from_server(url)

        print(f"  - {data['name']}")


def main():
    global call_count

    threads_num = 30

    log = Log(show_terminal=True)
    log.start_timer('Starting to retrieve data from the server')

    film6 = get_data_from_server(f'{TOP_API_URL}/films/6')
    call_count += 1
    print_dict(film6)

    # Shared queue
    q = queue.Queue()

    # Create consumer threads
    threads = []
    for i in range(threads_num):
        new_thread = threading.Thread(target=consumer, args=(q,))
        threads.append(new_thread)

    # Start all threads
    for thread in threads:
        thread.start()

    # Add urls to shared queue
    kinds = ['characters','planets','starships','vehicles','species']
    for kind in kinds:
        print(kind)
        for url in film6[kind]:
            q.put(url)

    # Implement sentinel to communicate end of queue (one for each thread)
    for i in range(threads_num):
        q.put(None)

    # Join all threads
    for thread in threads:
        thread.join()


    log.stop_timer('Total Time To complete')
    log.write(f'There were {call_count} calls to the server')

if __name__ == "__main__":
    main()
