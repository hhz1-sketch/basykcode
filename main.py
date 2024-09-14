from dance_map import dancemap
import logger 

logger = logger.getLogger(__name__)

def main():
  """
  Runs the program.
  """
  
  logger.info("Program is starting...")

  new_dancemap = dancemap.DanceMap()
  new_dancemap.run()

  logger.info("Program has finished.")

# Run the program
main()