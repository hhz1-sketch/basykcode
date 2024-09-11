import contextlib
import sys
import unittest
from unittest.mock import patch
import io
from dance_map.interactive_input import Handle_Interactive_Input

test_log_path = "tests/test_log.txt"

class TestInteractiveInput(unittest.TestCase):

  # Runs only once before all tests
  @classmethod
  def setUpClass(cls):
    # clear contents of output file (used for debugging purposes)
    cls.output_log = open(test_log_path, "w")
    cls.output_log.close()

  # Runs before each test
  def setUp(self):
    self.output_log = open(test_log_path, "a") # to append contents
    self.temporary_buffer = io.StringIO()
    self.ii_obj = Handle_Interactive_Input(stdout=self.temporary_buffer)

  def tearDown(self):
    self.output_log.write("--------------------------------------\n\n")
    self.output_log.close()

  """
  Put a mock input of mock_input, and get the output into test_log.txt
  """
  # @patch('sys.stdout', new_callable=io.StringIO)
  # @patch('builtins.input', side_effect=['../badname.csv', 'quit'])
  # def test_invalid_filename(self, mock_input, mock_output):
  #   # add header for test log file
  #   self.output_log.write("test_invalid_filename:\n")

  #   # Run the interactive input loop using the mock inputs
  #   self.ii_obj.cmdloop()
  #   output = mock_output.getvalue() # then retrieve the output

  #   # Assert that the input indeed had an error
  #   self.assertIn("ERROR", output, "There was no error")

  #   # add the contents to the test log file
  #   self.output_log.write(output)

  # """
  # Put a mock input of mock_input, and get the output into test_log.txt
  # """
  # @patch('sys.stdout', new_callable=io.StringIO)
  # @patch('builtins.input', side_effect=['tests/Template Responses', 'quit'])
  # def test_invalid_filetype(self, mock_input, mock_output):
  #   # add header for test log file
  #   self.output_log.write("test_invalid_filetype:\n")

  #   # Run the interactive input loop using the mock inputs
  #   self.ii_obj.cmdloop()
  #   output = mock_output.getvalue() # then retrieve the output

  #   # Assert that the input indeed had an error
  #   self.assertIn("ERROR", output, "There was no error")

  #   # add the contents to the test log file
  #   self.output_log.write(output)

  """
  Put a mock input of mock_input, and get the output into test_log.txt
  """
  @patch('sys.stdout', new_callable=io.StringIO)
  @patch('builtins.input', side_effect=["tests/Template Responses.csv\n", "\n", "_DANCE_NAME_1_", "qui", "quit"])
  def test_valid_filename(self, mock_input, mock_output):
    # with patch('builtins.input', side_effect=['tests/Template Responses.csv', 'quit']):
    # add header for test log file
    self.output_log.write("test_valid_filename:\n")

    # Run the interactive input loop using the mock inputs
    self.ii_obj.cmdloop()
    output = self.temporary_buffer.getvalue() # retrieve the output from Cmd.cmd library
    output += mock_output.getvalue() # retrieve output from the interactive_input code

    # Assert that the input indeed had an error
    # self.assertNotIn("ERROR", output, "There was an error when there should have been none")

    # add the contents to the test log file
    self.output_log.write(output)



"""
tests
- csv file is valid
- csv file is not valid
-> optional: csv file is deleted after being selected and properly used
- 0 dances inputted (press enter with no dances)
- 1 dance inputted with incorrect name
- 1 dance inputted with correct name, 1 dance with incorrect name
- 1 dance inputted with correct name, reach recap contains correct name and limits, type CONFIRM
- 1 dance inputted with correct name, reach recap contains correct name and limits, type random letters
- 1 dance inputted with correct name, reach recap contains correct name and limits, type quit
- 2+ dances inputted with correct name, reach recap contains correct names + limits, type CONFIRM
- 2+ dances inputted with correct name, reach recap contains correct names + limits, type random letters
- 2+ dances inputted with correct name, reach recap contains correct names + limits, type quit

"""

if __name__ == "__main__":
  unittest.main()