from dance_map import dancemap
import logging

logger = logging.getLogger(__name__)

def main():
  """
  Runs the program.
  """

  # Configure logging real quick
  logging.basicConfig(
    format="%(levelname)s @ %(asctime)s (%(name)s): %(message)s ",
    datefmt="%m/%d/%Y %I:%M:%S %p",
    filename='developer.log', 
    encoding='utf-8', 
    filemode='w', 
    level=logging.DEBUG)
  
  logger.info("Program is starting...")

  new_dancemap = dancemap.DanceMap()
  new_dancemap.run()

  logger.info("Program has finished.")

if __name__ == "__main__":
  main()