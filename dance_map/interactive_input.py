import pandas as pd
import cmd
import os

class Handle_Interactive_Input(cmd.Cmd):
    """
  class Handle_Interactive_Input interacts with the user through the terminal to
  prompt them about different questions regarding the properties of each dance.
  """
    
    def __init__(self, stdin=None, stdout=None):
      intro = '''
      Hello! Dance-Map is a program that matches dancers to dances using a round-robin
      algorithm based on the ranking preferences of each dancer and the capacity of each 
      dance. To quit at any point, type 'quit' and press enter. To continue, press enter
      on an empty line.
      '''
      self.question_level = 0                  # What stage of questioning are we on
      self.ready_to_exit_loop = False          # Are you ready to exit loop
      self.all_prompts = [                     # A list of all possible prompts
        "What is the name of the CSV file? ex: Commitment Form for 2023 KCN/LNY: ",
        "What is the name of the 1st dance? Be sure it matches the name listed on the Google form: ",
        "What is the maximum number of dancers this dance can take? ",
        "What is the name of the next dance? Be sure it matches the name listed on the Google form. \
        \nIf there are no more dances that need to be added, do not type anything and just press enter. "
      ]
      self.prompt = self.all_prompts[0]             # Initial prompt, changes based on level
      self.error_msg = ""

      # Info needed for the algorithm
      self.df: pd.DataFrame                    # A dataframe object of the CSV file
      self.successfully_finished_loop = False  # Was the user successfully prompted and received all valid answers
      self.filename = ""                       # Filename of the CSV file
      self.dance_name_and_limits = []          # Array of alternating strings (name of dance) and ints (max dancers)
      self.num_pairs: int                      # Number of dances

      super().__init__(stdin=stdin, stdout=stdout)

    """
    level 0: name of CSV file
    level 1: name of 1st dance
    level 2: max number of dancers in this dance
    level 3: name of next dance, or press enter without typing anything if you are done
    level 4: confirm your input by typing CONFIRM or type quit to exit
    

    (0 -> 1 -> 2 -> 3 (ready) -> 2 -> 3 (ready) -> 2 -> ...)

    prompt -> input entered -> precmd runs -> do_cmd runs -> postcmd runs -> prompt -> ...
    
    option 1: postcmd = clear terminal, then add the error msg! 

    """

    # question: how do you differentiate between a user pressing QUIT
    # or a user pressing continue? for example, if a user is at a 
    # place like level 2 where they have a dance and the limits for that dance,
    # and they press quit, how do we differentiate between that being a 
    # do not run the algo, and do run the algo bc im done with my inputs
    # answer: 

    def handle_level_0(self, arg):
      '''
      arg - filename of the CSV file
      '''
      # Error checking:
      # 1. Does the file exist
      # 2. Does the file have read permissions and therefore can be opened
      # 3. Is the file in a proper format (CSV) to be converted into a pandas dataframe

      try:
        f = open(arg, 'r')
        f.close()
        try:
          self.df = pd.read_csv(arg, index_col=False)
        except pd.errors.ParserError:
          self.error_msg = "ERROR: The file provided is not in a valid CSV format to be read from properly.\n"
          return
      except OSError:
        self.error_msg = "ERROR: The file given either does not exist or is not allowed to be read from.\n"
        return
      
      # Transition states
      self.question_level = 1
      self.prompt = self.all_prompts[self.question_level]

      # Store file info
      self.filename = arg

    def handle_level_1(self, arg):
      '''
      arg - name of the dance
      '''
      # Error checking:
      # 1. Is the provided dance name in the CSV file at all?
      modified_arg = f"Your Ranked Choices [{arg}]"
      if modified_arg not in self.df:
        self.error_msg = "ERROR: The name of the dance was not found in the provided file.\n"
        return
      
      # Transition states
      self.question_level = 2
      self.prompt = self.all_prompts[self.question_level]

      # Store dance info
      self.dance_name_and_limits.append(arg)
    

    def handle_level_2(self, arg):
      '''
      arg - specified maximum number of dancers for a given dance
      '''

      # Error checking:
      # 1. Does the input contain periods (decimals are a no-no, cus you want fractional dancers?)
      # 2. Is the input even a number?
      # 3. Is the numerical input greater than 0?
      try:
        # First, error check 1) for floats 2) for 0 or negative numbers 3) for non-numbers entirely
        if "." in arg:
          self.error_msg = "ERROR: No decimals, please. (how does that make sense)\n"
          return
        int_arg = int(arg) 
        if int_arg <= 0:
          self.error_msg = "ERROR: The dance maximum is less than or equal to 0.\n"
          return

      except ValueError:
        self.error_msg = "ERROR: You provided a word, not a number.\n"
        return

      # Transition states
      self.question_level = 3
      self.prompt = self.all_prompts[self.question_level]

      # Store dance info
      self.dance_name_and_limits.append(int_arg)

    def handle_level_3(self, arg):
      '''
      arg - specified maximum number of dancers for a given dance
      '''
      # Error checking:
      # 1. Is the provided dance name in the CSV file at all?
      modified_arg = f"Your Ranked Choices [{arg}]"
      # If the dance name is in the pandas object we're chilling
      if modified_arg not in self.df:
        self.error_msg = "ERROR: The name of the dance was not found in the provided file.\n"
        return
      
      # Transition states
      self.question_level = 2
      self.prompt = self.all_prompts[self.question_level]

      # Store dance info
      self.dance_name_and_limits.append(arg)

    def handle_level_4(self, arg):
      '''
      level 4: confirm your input by typing CONFIRM or type quit to exit
      arg - either CONFIRM or any other string (which are invalid inputs) 
      ('quit' and blank line cases are handled before this)
      '''
      if arg == 'CONFIRM':
        self.successfully_finished_loop = True
        return True
      else:
        self.error_msg = "ERROR: please type either CONFIRM or quit. Other answers are not accepted.\n"


    def do_quit(self, arg): 
      return True # exit no matter what

    # Most inputs from the user will go here
    def default(self, arg):
      if self.question_level == 0:
        return self.handle_level_0(arg)
      elif self.question_level == 1:
        return self.handle_level_1(arg)
      elif self.question_level == 2:
        return self.handle_level_2(arg)
      elif self.question_level == 3:
        return self.handle_level_3(arg)
      elif self.question_level == 4:
        return self.handle_level_4(arg)
      else:
        self.error_msg = "ERROR: bug that should be impossible just happened\n"
        return True

    # Attempts by the user to continue
    def emptyline(self):
      # do not exit, try to continue 
      # if not possible, for error reasons, show error
      if self.question_level == 3:
        self.question_level = 4
        self.prompt = self.generaterecapprompt()
      
    # Short helper fxn that clears the terminal
    def clearterminal(self):
      if os.name == 'nt': # for windows
        os.system('cls') 
      else: # for mac/linux
        os.system('clear')
    
    # Generate a recap of the user's inputs
    def generaterecapprompt(self):
      start_str = "You have currently selected the file \"{}\", and a total of {} dances:\n\n"
      additional_str = "{}. {} with a maximum of {} dancers\n"
      end_str = "\nType CONFIRM and press enter if this looks correct, or type quit and press enter to exit the program. "
      final_str = ""

      # error checking (should never happen but you never know)
      if len(self.dance_name_and_limits) < 2: # only 1 dance, and either dance or dance limit not inputted
        self.error_msg = "ERROR: a dance and dance limit pair has not been inputted yet.\n"
        return
      elif (len(self.dance_name_and_limits) % 2) != 0: # a dance without a dance limit has been inputted or vice versa
        self.error_msg = "ERROR: each dance does not have a corresponding dancer maximum.\n"
        return
      
      # Now we know it has to be 2+ items in self.dance_name_and_limits and number of items is even
      # Time to construct the string
      num_pairs = int(len(self.dance_name_and_limits) / 2)
      final_str = start_str.format(self.filename, num_pairs)
      for pair in range(num_pairs):
        final_str = final_str + additional_str.format(
          pair + 1,
          self.dance_name_and_limits[2 * pair], 
          self.dance_name_and_limits[(2 * pair) + 1]
        )
      final_str += end_str
      self.num_pairs = num_pairs
      return final_str
    
    def postcmd(self, stop, arg):
      self.clearterminal()

      # If there is a pending error message, print and consume it
      if self.error_msg != "":
        self.stdout.write(self.error_msg)
      self.error_msg = ""

      return stop
    
    def preloop(self):
      self.clearterminal()
      
    def postloop(self):
      # nice to haves: 
      '''
      if self.ready_to_exit_loop:
        print("Running the algorithm...")
      else:
        print("You have quit the program early. Thanks for using Dance_Map!")
        '''
      
  # TODO: can repeat dances, which shouldn't be allowed
    
if __name__ == "__main__":
  Handle_Interactive_Input().cmdloop()