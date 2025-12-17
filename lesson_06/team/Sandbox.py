import time
import random
import multiprocessing as mp

END_MESSAGE = 'All Done!!'

def sender(conn, msgs):
    
    for i, msg in enumerate(msgs):
        print(f"sending: {i} - {msg}")
        conn.send(msg)

    # for msg in msgs:
    #     conn.send(msg)

    # conn.send("")
    conn.send(None)
    conn.close()

def receiver(conn):

    time.sleep(5)

    while True:
        item = conn.recv()
        # if len(item) == 0:
        if item is None:
            break
        
        # print(item)

    conn.close()

if __name__ == "__main__":
    
    # msgs = []

    # for i in range(100000):
    #     msgs.append(random.choice(["hi", "hello", "hey", "you?"]))

    msgs = list(range(100000))

    parent, child = mp.Pipe()

    p1 = mp.Process(target=sender, args=(parent, msgs))
    p2 = mp.Process(target=receiver, args=(child,))

    p1.start()
    p2.start()

    p1.join()
    p2.join()
    