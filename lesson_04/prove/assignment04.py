"""
Course    : CSE 351
Assignment: 04
Student   : Tristan Maughan

3. Slightly Deficient

1-2 sentence Justification: Program is capable of running under 60 seconds, but not
consistently. Factors that contribute to randomness in run-duration cause the program
to oscillate between about 59 - 63 seconds. Also, Phoenix consistently fails to pass
the verification test...

Additional Information: ... However, all other cities pass the test. Phoenix always
has many more digits past the decimal place when compared to all other cities' average
temperatures. I do not know what is wrong in accumulation and/or calculation for Phoenix,
but it is clearly a little bit wonky.


Instructions:
    - review instructions in the course

In order to retrieve a weather record from the server, Use the URL:

f'{TOP_API_URL}/record/{name}/{recno}

where:

name: name of the city
recno: record number starting from 0

"""

import time
from common import *

from cse351 import *
import queue

THREADS = 200                 # TODO - set for your program
WORKERS = 10
RECORDS_TO_RETRIEVE = 5000  # Don't change


# ---------------------------------------------------------------------------
def retrieve_weather_data(q_in, q_out, main_sem, worker_sem):
    # TODO - fill out this thread function (and arguments)
    while True:
        main_sem.release()
        info = q_in.get()

        if info is None:
            q_out.put(None)
            break
        
        name, recno = info

        datum = get_data_from_server(f'{TOP_API_URL}/record/{name}/{recno}')
        date = datum['date']
        temp = datum['temp']


        q_out.put((name,date,temp))

        worker_sem.release()


# ---------------------------------------------------------------------------
# TODO - Create Worker threaded class
class WorkerThread(threading.Thread):

    def __init__(self, q_in, worker_sem, noaa):
        threading.Thread.__init__(self)
        self.q = q_in
        self.results = None
        self.noaa = noaa
        self.worker_sem = worker_sem
    
    def run(self):
        while True:
            with self.worker_sem:

                datum = self.q.get()

                if datum is None:
                    return

                self.noaa.add_datum(datum)



# ---------------------------------------------------------------------------
# TODO - Complete this class
class NOAA:

    def __init__(self):
        self.city_dict = {city: list() for city in CITIES}
    

    def add_datum(self, datum):

        city = datum[0]
        self.city_dict[city].append((datum[1],datum[2]))


    def get_temp_details(self, city):
        if len(self.city_dict[city]) < 1:
            return 0.0
        return sum(item[-1] for item in self.city_dict[city])/len(self.city_dict[city])


# ---------------------------------------------------------------------------
def verify_noaa_results(noaa):

    answers = {
        'sandiego': 14.5004,
        'philadelphia': 14.865,
        'san_antonio': 14.638,
        'san_jose': 14.5756,
        'new_york': 14.6472,
        'houston': 14.591,
        'dallas': 14.835,
        'chicago': 14.6584,
        'los_angeles': 15.2346,
        'phoenix': 12.4404,
    }

    print()
    print('NOAA Results: Verifying Results')
    print('===================================')
    for name in CITIES:
        answer = answers[name]
        avg = noaa.get_temp_details(name)

        if abs(avg - answer) > 0.00001:
            msg = f'FAILED  Expected {answer}'
        else:
            msg = f'PASSED'
        print(f'{name:>15}: {avg:<10} {msg}')
    print('===================================')


# ---------------------------------------------------------------------------
def main():

    log = Log(show_terminal=True, filename_log='assignment.log')
    log.start_timer()

    noaa = NOAA()

    # Start server
    data = get_data_from_server(f'{TOP_API_URL}/start')

    # Get all cities number of records
    print('Retrieving city details')
    city_details = {}
    name = 'City'
    print(f'{name:>15}: Records')
    print('===================================')
    for name in CITIES:
        city_details[name] = get_data_from_server(f'{TOP_API_URL}/city/{name}')
        print(f"{name:>15}: Records = {city_details[name]['records']:,}")
    print('===================================')


    records = RECORDS_TO_RETRIEVE

    # TODO - Create any queues, pipes, locks, barriers you need
    q_main = queue.Queue()
    main_slots = threading.Semaphore(10)

    q_workers = queue.Queue()
    worker_slots = threading.Semaphore(0)


    threads = [threading.Thread(target=retrieve_weather_data, args=(q_main,q_workers,main_slots,worker_slots)) for _ in range(THREADS)]
    
    workers = [WorkerThread(q_workers,worker_slots,noaa) for _ in range(WORKERS)]

    for t in threads:
        t.start()

    for w in workers:
        w.start()

    for city in CITIES:
        for i in range(RECORDS_TO_RETRIEVE):
            main_slots.acquire()
            q_main.put((city,i))
    
    for i in range(THREADS):
        q_main.put(None)



    for t in threads:
        t.join()

    for w in workers:
        w.join()



    # End server - don't change below
    data = get_data_from_server(f'{TOP_API_URL}/end')
    print(data)

    verify_noaa_results(noaa)

    log.stop_timer('Run time: ')


if __name__ == '__main__':
    main()

