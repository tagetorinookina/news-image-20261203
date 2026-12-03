#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261203.

Copies the bundled poster image to /output/entry.png.
The poster itself is drawn by generate_image.py.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "image.png"), "/output/entry.png")


if __name__ == "__main__":
    main()
