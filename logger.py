"""
A wrapper for the python library 'logging', but with a custom logging configuration
"""

import logging

def setup_logging():
  logging.basicConfig(
    format="%(levelname)s @ %(asctime)s (%(name)s): %(message)s ",
    datefmt="%m/%d/%Y %I:%M:%S %p",
    filename='developer.log', 
    encoding='utf-8', 
    filemode='w', 
    level=logging.DEBUG)

def getLogger(name: str):
  return logging.getLogger(name)

# Will run once imported
setup_logging()