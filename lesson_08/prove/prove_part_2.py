"""
Course: CSE 351 
Assignment: 08 Prove Part 2
File:   prove_part_2.py
Author: Tristan Maughan

Purpose: Part 2 of assignment 8, finding the path to the end of a maze using recursion.

Instructions:
- Do not create classes for this assignment, just functions.
- Do not use any other Python modules other than the ones included.
- You MUST use recursive threading to find the end of the maze.
- Each thread MUST have a different color than the previous thread:
    - Use get_color() to get the color for each thread; you will eventually have duplicated colors.
    - Keep using the same color for each branch that a thread is exploring.
    - When you hit an intersection spin off new threads for each option and give them their own colors.

This code is not interested in tracking the path to the end position. Once you have completed this
program however, describe how you could alter the program to display the found path to the exit
position:

What would be your strategy?

The idea that I am imagining is that I would create a list to hold x-y coordinate tuples, duplicate that
list everytime a successful move is made, append the coordinates of the new position to the duplicated
list, and then feed that list into the recursive thread function to repeat this process. Finally, only
the thread that finds the end would return its list, and then that returned list could be used to change
the colors of the coordinates it contains to reveal the full path.

Why would it work?

I believe it would work because each thread would hold its own unique list of position tuples that
lead from the start to its current position, and accessing only the final thread's list would
be adequate in obtaining the full path from the start to the finish of the maze.

"""

import math
import threading 
from screen import Screen
from maze import Maze
import sys
import cv2

# Include cse 351 files
from cse351 import *

SCREEN_SIZE = 700
COLOR = (0, 0, 255)
COLORS = (
    (0,0,255),
    (0,255,0),
    (255,0,0),
    (255,255,0),
    (0,255,255),
    (255,0,255),
    (128,0,0),
    (128,128,0),
    (0,128,0),
    (128,0,128),
    (0,128,128),
    (0,0,128),
    (72,61,139),
    (143,143,188),
    (226,138,43),
    (128,114,250)
)
SLOW_SPEED = 100
FAST_SPEED = 0

# Globals
current_color_index = 0
thread_count = 0
stop = False
speed = SLOW_SPEED

def get_color():
    """ Returns a different color when called """
    global current_color_index
    if current_color_index >= len(COLORS):
        current_color_index = 0
    color = COLORS[current_color_index]
    current_color_index += 1
    return color


# TODO: Add any function(s) you need, if any, here.


def solve_find_end(maze):
    """ Finds the end position using threads. Nothing is returned. """
    # When one of the threads finds the end position, stop all of them.
    global thread_count
    threads = []
    x0, y0 = maze.get_start_pos()

    # maze_lock = threading.Lock()

    def thread_recursive_search(maze, x, y, color, threads_list):
        global stop
        global thread_count

        maze.move(x,y, color)

        if maze.at_end(x,y):
            # print("Spot 1")
            stop = True
            return

        if stop:
            # print("Spot 2")
            return

        num_moves = maze.get_possible_moves(x,y)

        # with maze_lock:
        if num_moves != 0:
            # print("Spot 3")
            for move in set(maze.get_possible_moves(x,y)):
                row, col = move
                # print("Spot 3.5")

                if not maze.can_move_here(row, col):
                    num_moves -= 1
                    # print("Spot 4")

        if num_moves == 0:
            # print("Spot 5")
            return

        i = 1
        all_moves = len(maze.get_possible_moves(x,y))
        for move in set(maze.get_possible_moves(x,y)):
            # print("Number of moves:", all_moves, "i =", i)
            row, col = move
            # print("Spot 6")

            # maze_lock.acquire()
            if maze.can_move_here(row,col):
                if i == all_moves:
                    thread_recursive_search(maze, row, col, color, threads_list)
                    # maze_lock.release()
                    # print("Spot 7")

                else:
                    i += 1
                    new_color = get_color()
                    new_thread = threading.Thread(target=thread_recursive_search,args=(maze, row, col, new_color, threads_list))
                    new_thread.start()
                    # maze_lock.release()
                    # print("Thread Created")
                    thread_count += 1
                    threads_list.append(new_thread)
                    # print("Spot 8")

    first_color = get_color()
    first_thread = threading.Thread(target=thread_recursive_search,args=(maze, x0, y0, first_color, threads))
    first_thread.start()
    thread_count += 1
    threads.append(first_thread)

    for t in threads:
        t.join()


    global stop
    stop = False





def find_end(log, filename, delay):
    """ Do not change this function """

    global thread_count
    global speed

    # create a Screen Object that will contain all of the drawing commands
    screen = Screen(SCREEN_SIZE, SCREEN_SIZE)
    screen.background((255, 255, 0))

    maze = Maze(screen, SCREEN_SIZE, SCREEN_SIZE, filename, delay=delay)

    solve_find_end(maze)

    log.write(f'Number of drawing commands = {screen.get_command_count()}')
    log.write(f'Number of threads created  = {thread_count}')

    done = False
    while not done:
        if screen.play_commands(speed): 
            key = cv2.waitKey(0)
            if key == ord('1'):
                speed = SLOW_SPEED
            elif key == ord('2'):
                speed = FAST_SPEED
            elif key == ord('q'):
                exit()
            elif key != ord('p'):
                done = True
        else:
            done = True


def find_ends(log):
    """ Do not change this function """

    files = (
        ('very-small.bmp', True),
        ('very-small-loops.bmp', True),
        ('small.bmp', True),
        ('small-loops.bmp', True),
        ('small-odd.bmp', True),
        ('small-open.bmp', False),
        ('large.bmp', False),
        ('large-loops.bmp', False),
        ('large-squares.bmp', False),
        ('large-open.bmp', False),
    )

    log.write('*' * 40)
    log.write('Part 2')
    for filename, delay in files:
        filename = f'./mazes/{filename}'
        log.write()
        log.write(f'File: {filename}')
        find_end(log, filename, delay)
    log.write('*' * 40)


def main():
    """ Do not change this function """
    sys.setrecursionlimit(5000)
    log = Log(show_terminal=True)
    find_ends(log)


if __name__ == "__main__":
    main()