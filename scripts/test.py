import pandas as pd
import cmd
import os

class Handle_Interactive_Input(cmd.Cmd):
    intro = '''
    Hello! Dance-Map is a program that matches dancers to dances using a round-robin
    algorithm based on the ranking preferences of each dancer and the capacity of each 
    dance. To quit at any point, type 'quit' and press enter. To continue, press enter
    on an empty line.
    '''
    question_level = 0                  # What stage of questioning are we on
    ready_to_exit_loop = False          # Are you ready to exit loop
    all_prompts = [                     # A list of all possible prompts
      "What is the name of the CSV file? ex: Commitment Form for 2023 KCN/LNY: ",
      "What is the name of the 1st dance? Be sure it matches the name listed on the Google form: ",
      "What is the maximum number of dancers this dance can take? ",
      "What is the name of the next dance? Be sure it matches the name listed on the Google form. \
      If there are no more dances that need to be added, do not type anything and just press enter. "
    ]
    prompt = all_prompts[0]             # Initial prompt, changes based on level
    error_msg = ""

    # Info needed for the algorithm
    df: pd.DataFrame                    # A dataframe object of the CSV file
    successfully_finished_loop = False  # Did the loop successfully exit
    filename = ""                       # Filename of the CSV file
    dance_name_and_limits = []          # Array of alternating strings (name of dance) and ints (max dancers)


    """
    level 0: name of CSV file
    level 1: name of 1st dance
    level 2: max number of dancers in this dance
    level 3: name of next dance, or press enter without typing anything if you are done
    recap (not a level): confirm your input by typing CONFIRM or type quit to exit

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

    '''
    arg - filename of the CSV file
    '''
    def handle_level_0(self, arg):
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
          self.error_msg = "ERROR: The file provided is not in a valid CSV format to be read from properly."
          return

        self.question_level = 1
        self.prompt = self.all_prompts[self.question_level]
        self.filename = arg
      except OSError:
        self.error_msg = "ERROR: The file given either does not exist or is not allowed to be read from."

    '''
    arg - name of the dance
    '''
    def handle_level_1(self, arg):
      # Error checking:
      # 1. Is the provided dance name in the CSV file at all?
      modified_arg = f"Your Ranked Choices [{arg}]"
      if modified_arg in self.df:
        self.question_level = 2
        self.prompt = self.all_prompts[self.question_level]
        self.dance_name_and_limits.append(arg)
      else:
        self.error_msg = "ERROR: The name of the dance was not found in the provided file."

    '''
    arg - specified maximum number of dancers for a given dance
    '''
    def handle_level_2(self, arg):

      # Error checking:
      # 1. Does the input contain periods (decimals are a no-no, cus you want fractional dancers?)
      # 2. Is the input even a number?
      # 3. Is the numerical input greater than 0?
      try:
        # First, error check 1) for floats 2) for 0 or negative numbers 3) for non-numbers entirely
        if "." in arg:
          self.error_msg = "ERROR: No decimals, please. (how does that make sense)"
          return
        int_arg = int(arg) 
        if int_arg <= 0:
          self.error_msg = "ERROR: The dance maximum is less than or equal to 0."
          return
        
        self.question_level = 3
        self.ready_to_exit_loop = True
        self.prompt = self.all_prompts[self.question_level]
        self.dance_name_and_limits.append(int_arg)
        
      except ValueError:
        self.error_msg = "ERROR: You provided a word, not a number."

    '''
    arg - name of the dance 
    '''
    def handle_level_3(self, arg):
      # Error checking:
      # 1. Is the provided dance name in the CSV file at all?
      modified_arg = f"Your Ranked Choices [{arg}]"
      # If the dance name is in the pandas object we're chilling
      if modified_arg in self.df:
        self.question_level = 2
        self.prompt = self.all_prompts[self.question_level]
        self.ready_to_exit_loop = False
        self.dance_name_and_limits.append(arg)
      else:
        self.error_msg = "ERROR: The name of the dance was not found in the provided file."

    def do_quit(self, arg):  
      return True # exit no matter what

    # Most inputs from the user will go here
    def default(self, arg):
      print(f"the message was: {arg}")
      if self.question_level == 0:
        self.handle_level_0(arg)
      elif self.question_level == 1:
        self.handle_level_1(arg)
      elif self.question_level == 2:
        self.handle_level_2(arg)
      elif self.question_level == 3:
        self.handle_level_3(arg)
      else:
        self.error_msg = "ERROR: bug that should be impossible just happened"
        return True

    # Attempts by the user to continue
    def emptyline(self):
      # do not exit, try to continue 
      # if not possible, for error reasons, show error
      if self.ready_to_exit_loop:
        
        self.successfully_finished_loop = True
        return True
    
    # Short helper fxn that clears the terminal
    def clearterminal(self):
      if os.name == 'nt': # for windows
        os.system('cls') 
      else: # for mac/linux
        os.system('clear')

    # Give the user a recap of their answers
    # def confirminput(self):

      
    
    def postcmd(self, stop, arg):
      self.clearterminal()

      # If there is a pending error message, print and consume it
      if self.error_msg != "":
        print(self.error_msg)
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
  # TODO: should give a recap at the end
      
    
      
        

    
Handle_Interactive_Input().cmdloop()