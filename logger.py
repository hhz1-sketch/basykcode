"""
A wrapper for the python library 'logging', but with a custom logging configuration
"""

import logging

def setup_logging():
  logging.basicConfig(
    format="%(levelname)-7s @ %(asctime)s (%(name)s:%(lineno)s - %(funcName)s): %(message)s ",
    datefmt="%I:%M:%S %p",
    filename='dev.log', 
    encoding='utf-8', 
    filemode='w', 
    level=logging.DEBUG)

def getLogger(name: str):
  return logging.getLogger(name)

# Will run once imported
setup_logging()