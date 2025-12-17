"""
Course: CSE 351
Assignment: 06
Author: Tristan Maughan

4. Meets requirements

1-2 sentence Justification: Program uses processes to do image conversion and to place
images in final folder. Program has main process read-in data and place them on a queue.
First two image conversion processes pull from one queue and place onto another queue, while the
third and final image conversion process only pulls from a queue and writes processed data onto
file.


Instructions:

- see instructions in the assignment description in Canvas

""" 

import multiprocessing as mp
import os
import cv2
import numpy as np

from cse351 import *

# Folders
INPUT_FOLDER = "faces"
STEP1_OUTPUT_FOLDER = "step1_smoothed"
STEP2_OUTPUT_FOLDER = "step2_grayscale"
STEP3_OUTPUT_FOLDER = "step3_edges"
# STEP3_OUTPUT_FOLDER = "/Users/tristanmaughan/Desktop/School/S9 Fall 2025/Parallelism and Concurrency/cse351-student-version/lesson_06/prove/step3_edges"

# Parameters for image processing
GAUSSIAN_BLUR_KERNEL_SIZE = (5, 5)
CANNY_THRESHOLD1 = 75
CANNY_THRESHOLD2 = 155

# Allowed image extensions
ALLOWED_EXTENSIONS = ['.jpg']

# ---------------------------------------------------------------------------
def create_folder_if_not_exists(folder_path):
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        print(f"Created folder: {folder_path}")

# ---------------------------------------------------------------------------
def task_smooth_image(kernel_size, q_in, q_out):
    processed_count = 0
    while True:
        img,filename = q_in.get()
        if img is None:
            q_out.put((None,None))
            print("Finished: Image Smoothing")
            break
        q_out.put((cv2.GaussianBlur(img, kernel_size, 0),filename))
        processed_count += 1
        # if processed_count % 1000 == 0:
        #     print(f"Processed {processed_count} (Smooth)")

# ---------------------------------------------------------------------------
def task_convert_to_grayscale(q_in, q_out):
    processed_count = 0
    while True:
        img,filename = q_in.get()
        if img is None:
            q_out.put((None,None))
            print("Finished: Image Grayscale")
            break
        if len(img.shape) == 2 or (len(img.shape) == 3 and img.shape[2] == 1):
            print("HERE")
            q_out.put((img,filename)) # Already grayscale
        processed_count += 1
        q_out.put((cv2.cvtColor(img, cv2.COLOR_BGR2GRAY),filename))
        # if processed_count % 1000 == 0:
        #     print(f"Processed {processed_count} (Grayscale)")


# ---------------------------------------------------------------------------
def task_detect_edges(threshold1, threshold2, q_in, output_folder):
    processed_count = 0
    while True:
        img, filename = q_in.get()
        if img is None:
            print("Finished: Image Edges")
            break
        if len(img.shape) == 3 and img.shape[2] == 3:
            print("Warning: Applying Canny to a 3-channel img. Converting to grayscale first for Canny.")
            processed_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        elif len(img.shape) == 3 and img.shape[2] != 1 : # Should not happen with typical imgs
            print(f"Warning: Input image for Canny has an unexpected number of channels: {img.shape[2]}")
            processed_img = img # Or raise error
        else:
            processed_img = cv2.Canny(img, threshold1, threshold2)
        output_image_path = os.path.join(output_folder, filename)
        cv2.imwrite(output_image_path, processed_img)
        processed_count += 1
        # if processed_count % 1000 == 0:
        #     print(f"Processed {processed_count} (Edges)")

# ---------------------------------------------------------------------------
def read_images_in_folder(input_folder,              # input folder with images
                             que_out):

    # print(f"\nProcessing images from '{input_folder}' to '{que_out}'...")

    read_count = 0
    for filename in os.listdir(input_folder):
        file_ext = os.path.splitext(filename)[1].lower()
        if file_ext not in ALLOWED_EXTENSIONS:
            continue

        input_image_path = os.path.join(input_folder, filename)

        try:
            # Read the image
            img = cv2.imread(input_image_path)

            if img is None:
                print(f"Warning: Could not read image '{input_image_path}'. Skipping.")
                continue

            # Put image onto queue
            que_out.put((img,filename))

            read_count += 1

            # if read_count % 1000 == 0:
            #     print("Read-in", read_count, " images")
        except Exception as e:
            print(f"Error processing file '{input_image_path}': {e}")

    print(f"Finished processing. {read_count} images put into queue.")

# ---------------------------------------------------------------------------
def run_image_processing_pipeline():
    print("Starting image processing pipeline...")

    # TODO
    # - create queues
    q_smooth = mp.Queue()
    q_gray = mp.Queue()
    q_edge = mp.Queue()

    # - create barriers
    # bar_smooth = mp.Barrier()
    # bar_gray = mp.Barrier()
    # bar_edge = mp.Barrier()

    smooth_slots = mp.Semaphore()
    gray_slots = mp.Semaphore()
    edge_slots = mp.Semaphore()

    # - create the three processes groups
    num_processes = 1

    processes_smooth = [mp.Process(target=task_smooth_image, args=(GAUSSIAN_BLUR_KERNEL_SIZE, q_smooth, q_gray)) for _ in range(num_processes)]
    processes_gray = [mp.Process(target=task_convert_to_grayscale, args=(q_gray, q_edge)) for _ in range(num_processes)]
    processes_edge = [mp.Process(target=task_detect_edges, args=(CANNY_THRESHOLD1, CANNY_THRESHOLD2, q_edge, STEP3_OUTPUT_FOLDER)) for _ in range(num_processes)]

    for p in processes_smooth + processes_gray + processes_edge:
        p.start()


    read_images_in_folder(INPUT_FOLDER, q_smooth)
    for i in range(num_processes):
        q_smooth.put((None,None))

    for p in processes_smooth + processes_gray + processes_edge:
        p.join()

    print("\nImage processing pipeline finished!")
    print(f"Original images are in: '{INPUT_FOLDER}'")
    print(f"Edge images are in: '{STEP3_OUTPUT_FOLDER}'")


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    log = Log(show_terminal=True)
    log.start_timer('Processing Images')


    run_image_processing_pipeline()


    log.write()
    log.stop_timer('Total Time To complete')
