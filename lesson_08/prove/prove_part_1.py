"""
Course: CSE 251 
Assignment: 08 Prove Part 1
File:   prove_part_1.py
Author: Tristan Maughan

Purpose: Part 1 of assignment 8, finding the path to the end of a maze using recursion.

Instructions:

- Do not create classes for this assignment, just functions.
- Do not use any other Python modules other than the ones included.
- Complete any TODO comments.
"""

import math
from screen import Screen
from maze import Maze
import cv2
import sys

# Include cse 351 files
from cse351 import *

SCREEN_SIZE = 800
COLOR = (0, 0, 255)
SLOW_SPEED = 100
FAST_SPEED = 1
speed = SLOW_SPEED

# TODO: Add any functions needed here.

def solve_path(maze):
    """ Solve the maze and return the path found between the start and end positions.  
        The path is a list of positions, (x, y) """
    path = []
    
    # TODO: Solve the maze recursively while tracking the correct path.
    # Hint: You can create an inner function to do the recursion
    
    END_FOUND = False   # Initialize nonlocal variable for recursive function
    x0, y0 = maze.get_start_pos()   # Get start position (x0,y0) for maze

    # Recursive function to run through maze and identify a path to the end
    def recurs_function(x, y):
        nonlocal END_FOUND

        # Change color of current position to RED
        maze.move(x, y, COLOR)

        # Base case — end of maze is found
        if maze.at_end(x, y):
            path.append((x,y))  # Add end-position to path list
            END_FOUND = True # Alter end-condition for recursion to True
            return # End recursion
        
        # For loop to execute recursion for each available 1-step move from current position
        for move in maze.get_possible_moves(x,y):
            row, col = move # update 'current' (x,y) to next "move" being taken
            
            # Check if new position has already been moved to previously
            if maze.can_move_here(row,col):
                recurs_function(row, col)   # Execute recursion on new 'current' position

            # Check if end of maze has been found (Base case)
            if END_FOUND:
                path.append((row, col)) # Append current position to path-list
                return # End this layer of recursion
            
            # Alter current position's color to GREY
            maze.restore(row, col)

    # Begin recursion with initial maze position (x0,y0)
    recurs_function(x0, y0)
    return path # Return path to end in a list of positions


def get_path(log, filename):
    """ Do not change this function """
    # 'Maze: Press "q" to quit, "1" slow drawing, "2" faster drawing, "p" to play again'
    global speed

    # create a Screen Object that will contain all of the drawing commands
    screen = Screen(SCREEN_SIZE, SCREEN_SIZE)
    screen.background((255, 255, 0))

    maze = Maze(screen, SCREEN_SIZE, SCREEN_SIZE, filename)

    path = solve_path(maze)

    log.write(f'Drawing commands to solve = {screen.get_command_count()}')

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

    return path


def find_paths(log):
    """ Do not change this function """

    files = (
        'very-small.bmp',
        'very-small-loops.bmp',
        'small.bmp',
        'small-loops.bmp',
        'small-odd.bmp',
        'small-open.bmp',
        'large.bmp',
        'large-loops.bmp',
        'large-squares.bmp',
        'large-open.bmp'
    )

    log.write('*' * 40)
    log.write('Part 1')
    for filename in files:
        filename = f'./mazes/{filename}'
        log.write()
        log.write(f'File: {filename}')
        path = get_path(log, filename)
        log.write(f'Found path has length     = {len(path)}')
    log.write('*' * 40)


def main():
    """ Do not change this function """
    sys.setrecursionlimit(5000)
    log = Log(show_terminal=True)
    find_paths(log)


if __name__ == "__main__":
    main()