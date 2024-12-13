__author__ = 'Stephen.Swannell'

import os
import PIL.Image
import PIL.ImageChops
import pyscreenshot as screen
import win32gui
import time


def compare_images(image1, image2):
    """
    Compares to image files and generates image files showing the region of difference
    AFX-72: POC: Comparing two images in Python
    """
    # Open images
    im1 = PIL.Image.open(image1)
    im2 = PIL.Image.open(image2)

    # Get the bounding box for the difference between im1 and im2
    diff_region = PIL.ImageChops.difference(im1, im2).getbbox()

    def generate_diff_image(im_file, im, diff_region):
        """
        prepares a diff image and saves it to a file.
        all regions considered equal are greyed out, while differences remain un-touched
        """
        # Build the diff filename
        file_info = os.path.splitext(im_file)
        diff_file = file_info[0] + '_diff' + file_info[1]

        # copy bounding box
        im_region = im.crop(diff_region)

        # now darken original images
        im = im.point(lambda p: p * 0.5)

        # Paste original bounding boxes back on to image
        if diff_region is not None:
            im.paste(im_region, diff_region)

        # Save resulting image
        im.save(diff_file)

    generate_diff_image(image1, im1, diff_region)
    generate_diff_image(image2, im2, diff_region)


def capture_screen(capture_file):
    """
    Captures the entire screen and saves it to the file specified
    """
    im = screen.grab()
    screen.grab_to_file(capture_file)


def capture_window(window_title, capture_file):
    """
    Captures the required window based on title and saves it to the file specified
    """
    size = get_window_size(window_title)
    im = screen.grab(bbox=size)
    im.save(capture_file)


def get_window_size(window_title):
    """
    returns the dimensions of the window if found
    """
    hwnd = get_window_hwnd(window_title)
    rect = win32gui.GetWindowRect(hwnd)
    return rect[0], rect[1], rect[2], rect[3]


def get_window_hwnd(window_title):
    """
    returns the window handle of a window matching title.
    Also sets the window to the foreground.
    """
    hwnd = win32gui.FindWindow(None, window_title)
    if hwnd:
        set_focus_to_window(hwnd)
    return hwnd


def set_focus_to_window(hwnd):
    """
    Sets the window to the foreground
    """
    win32gui.SetForegroundWindow(hwnd)
    time.sleep(5)


def run_capture_examples():
    """
    Pre-requisite: Launch Notepad and ensure the window title is 'Untitled - Notepad'
    """
    # TODO: Support finding a window using regexp
    capture_screen('C:\MSTestConfig\ScreenDump.jpg')
    capture_window('Untitled - Notepad', 'C:\MSTestConfig\Notepad.jpg')


def run_image_examples():
    """
    Run a few examples to show some comparisons in action
    """
    base_dir = r'M:\MarkitWire_QTP\Auto_Python\KeywordTest\tests\Files'

    cases = [['Notepad1.jpg', 'Notepad2.jpg'],
             ['Excel1.jpg',   'Excel2.jpg'],
             ['Chrome1.jpg',  'Chrome2.jpg']]

    for image1, image2 in cases:
        image1 = os.path.join(base_dir, image1)
        image2 = os.path.join(base_dir, image2)
        compare_images(image1, image2)
