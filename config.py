import os

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.path.join(ROOT_DIR, "storage")
FAT_DIR = os.path.join(STORAGE_DIR, "fat")
BLOCKS_DIR = os.path.join(STORAGE_DIR, "blocks")

MAX_BLOCK_SIZE = 20


