import csv
from unicodedata import name
import pandas as pd
from collections import defaultdict
import random
import copy
import os
import sys
from .interactive_input import Handle_Interactive_Input
import logger

logger = logger.getLogger(__name__)

class Dance:
    """
    The Dance class represents a single dance.
    """
    def __init__(self, name_, total_spots_):
        # initialized with all empty spots
        self.name = name_
        self.total_spots = total_spots_
        self.spots_remaining = total_spots_
        self.members = []

        # Applicants
        self.num_applied = 0
        self.applicants = []
    
    def is_full(self):
        return self.spots_remaining <= 0

    def add_applicant(self, applicant):
        self.num_applied += 1
        self.applicants.append(applicant)

    def fill_a_spot(self, elm):
        # if you are trying to fill a spot when dance is full, big no no
        if not self.is_full(): # has space
            self.spots_remaining -= 1
            self.members.append(elm)
        # this means you are trying to add to a full dance... returns error
        else:
            logger.error("fill_a_spot error!!!!")
            logger.error("remaining spots: " + str(self.spots_remaining))
            logger.error("tried to add " + str(self.members))
    
    def get_name(self):
        return self.name
    
    def get_members(self):
        return self.members
    
    def get_applicants(self):
        return self.applicants
    
    def get_total_spots(self):
        return self.total_spots

class DanceMap:
    """
    A class that handles the methods required to process a user's input, process it,
    and return a CSV output. Processing refers to distributing each dancer into each
    of their desired dances based on their ranked preferences.
    """

    # Create DanceMap instance (which contains an input_handler object)
    def __init__(self, path_for_result_files: str = "."):
        self.input_handler = Handle_Interactive_Input()
        logger.info("input handler: %s", self.input_handler)
        self.results_parent_path = path_for_result_files # path where the results folder will be created

        self.filename = ""
        self.cols = [
            "NET ID",  
            "How many dances do you want to participate in?"
        ]
        self.dances = []
        self.ranked_map = {}
        self.selection_table = []
        self.dance_list = []
        self.dance_map = defaultdict(list)  # hold the final mapping of dancers to dances 
        self.output_txt = ""     

    def prompt_user_interactively(self):
        """
        prompt_user_interactively prompts the user using the terminal to
        input information, retrieving the user's input CSV file, desired dances, 
        and the limit for each dance.
        """
        self.input_handler.cmdloop()

    def process_user_input(self) -> bool:
        """
        process_user_input processes the user's input and populates
        several of DanceMap's fields. Returns a bool indicating whether
        the user's input was valid.
        """

        if self.input_handler.successfully_finished_loop == False:
            logger.info("User exited the loop prematurely; no output")
            return False

        name_and_limits = self.input_handler.dance_name_and_limits
        logger.info("input_handler returns with the values: %s", name_and_limits)
        self.filename = self.input_handler.filename
        # This should never happen: invalid input
        if ((len(name_and_limits) % 1) == 1):
            logger.error("ERROR: user input is formatted incorrectly")
            return False
        
        # Build the col and dance lists
        col_str = "Your Ranked Choices [{dance_name}]"
        for idx in range(int(len(name_and_limits) / 2)):
            dance_name = name_and_limits[2 * idx]
            dance_limit = name_and_limits[2 * idx + 1]
            self.dances.append((dance_name, dance_limit))
            self.cols.append(col_str.format(dance_name=dance_name))
        
        # debug purposes
        logger.debug("dances: %s", self.dances)
        logger.debug("cols: %s", self.cols)
        return True
        
    # Miscellaneous Functions
    def find_smallest_nonzero_idx(self, lst):
        """
        index_of_min is a helper function that gets the smallest
        non-zero number in the list. If there are multiple, it will
        choose the first one.

        returns index of the minimum value that is greater than 0
        assumes length of list is greater than 0
        assumes at least 1 value in list is > 0
        """
        
        # If the list has no items, thats a problem
        lst_copy = lst.copy()
        if len(lst_copy) == 0:
            return -1
        
        # Prepare the list to find the minimum
        num_zeros = 0
        for item_idx in range(len(lst_copy)):
            item = lst_copy[item_idx]
            # If items in the list are not allowed, return with an error
            if type(item) not in (int, float) or item < 0:
                return -1

            if item == 0:
                num_zeros += 1
                lst_copy[item_idx] = float('inf')
        
        # If the list has only 0s, that's a problem
        if num_zeros == len(lst_copy):
            return -1
        
        # Find the minimum
        minimum_idx = lst_copy.index(min(lst_copy))
        return minimum_idx

    def get_dance_info_as_str(self, a_dance_list):
        """
        get_dance_info_as_str is a helper function.

        Given a list of dances, returns a string with information about each dance's 
        members.
        """
        dance_format_str = '''{dance_name} has the following members: {members}
    applied:    {num_applied} dancers applied
    selected:   {num_selected} dancers were selected
    total:      {num_total_spots} total spots
'''
        dances_str = ""
        for i in range(len(a_dance_list)):
            dance_name = a_dance_list[i].get_name()
            members = str(a_dance_list[i].get_members())
            num_applied = len(a_dance_list[i].get_applicants())
            num_selected = len(a_dance_list[i].get_members())
            num_total_spots = str(a_dance_list[i].get_total_spots())

            dances_str += dance_format_str.format(
                dance_name=dance_name,
                members=members,
                num_applied=num_applied,
                num_selected=num_selected,
                num_total_spots=num_total_spots
            )
                
        return dances_str
    
    def validate_dancer_inputs(self, ranked_map):
        """
        Validates ranked_map in case users ranked more dances than they wanted to be in (this is fine),
        or if users put a higher number of dances than they ranked (this is probably a user error)
        """
        for net_id, num_dances_and_ranking in ranked_map.items():
            # calculate number of dances they ranked
            max_num_dances = num_dances_and_ranking[0]
            ranking_of_dances = num_dances_and_ranking[1:]
            
            num_dances_ranked = 0
            for i in ranking_of_dances:
                if i != 0:
                    num_dances_ranked += 1
            
            if max_num_dances > num_dances_ranked:
                logger.warning("dancer (netid: %s) said they wanted to participate in %s dances but ranked %s dances", 
                               net_id,
                               max_num_dances,
                               num_dances_ranked)
        

    def preprocess_data(self):
        """
        preprocess_data reads the csv file, trims the data, and creates an internal
        representation (ranked_map).
        """
        logger.debug("Entering preprocess_data")

        # We don't need this generated file folder, we never really did
        # If the directory where we put these junk csv files doesn't exist, make it
        # generated_dir_exists = os.path.exists(self.generated_files_path)
        # if not generated_dir_exists:
        #     os.makedirs(self.generated_files_path)

        # Read the csv file provided by the user.
        # NAH we are not making this csv we don't need it
        df = pd.read_csv(self.filename, index_col=False, usecols=self.cols)[self.cols]
        df = df.dropna()
        np_df = df.to_numpy() # numpy 2D array of the dataframe
        
        # Construct the ranked_map 
        # maps netID -> array of numbers
        # where the first number in the array is the number of dances they want to be in
        # other numbers are the ranking
        # this is a terrible data structure one day ill revamp it...
        for row in np_df:
            self.ranked_map[row[0]] = [int(x) for x in row[1:]]

    def populate_objects(self):
        """
        populate_objects populates the other data structures necessary for running
        the placement algorithm (selection_map, ranked_list)
        """

        # todo: change it to be 4+ as 1 group -> 5+ dances as 1 group [since there are 7 dances now]
        for i in range(5): # hard coded for number of selection groups (5)
            self.selection_table.append([])

        for dancer, ranked_list in self.ranked_map.items():
            num_committed = ranked_list[0]
            if num_committed >= 4:
                self.selection_table[4].append(dancer)
            else:
                self.selection_table[num_committed].append(dancer)

        logger.info("selection table: %s", self.selection_table) # all working

        # task #3: count number of dancers for each group (based on num of committed dances)
        self.append_to_output_file("Dancers based on commitments:")
        for num_committed in range(len(self.selection_table)): # hard coded s
            num_dancers = str(len(self.selection_table[num_committed]))
            if num_committed >= 4:
                dance_committed_info = f"{num_dancers} dancers have committed to {num_committed}+ dances."
                self.append_to_output_file(dance_committed_info)
            else:
                dance_committed_info = f"{num_dancers} dancers have committed to {num_committed} dances."
                self.append_to_output_file(dance_committed_info)
        self.append_to_output_file("")


        # task #4: create a list of Dance objects to call later on
        for dance in self.dances:
            self.dance_list.append(Dance(dance[0], dance[1]))

        # go through ranked_map to see who has committed to what dances
        for dancer, ranked_list in self.ranked_map.items():
            for i in range(1, len(ranked_list)):
                if ranked_list[i] > 0: # if someone is interested, they ranked it non-zero
                    self.dance_list[i - 1].add_applicant(dancer)

    def process_data(self):
        """
        process_data does the sorting of each dancer into their desired dances.
        """

        self.validate_dancer_inputs(self.ranked_map)
        dancers_left = True
        while dancers_left:
            for group in self.selection_table:
                if len(group) != 0: # if the group isnt empty
                    #print("group isn't empty")
                    group_copy = copy.deepcopy(group) # to make sure group_copy doesn't copy same list object we are going around and around so...
                    # while there are still ppl in the group who haven't chosen
                    while len(group_copy) > 0:
                        dancer_netid = random.choice(group_copy)

                        # REWIND PT 1 (repeat until dance is chosen)
                        chose_dance = False
                        while not chose_dance:
                            num_dances_and_ranking = self.ranked_map[dancer_netid] # update ranking (just for readability in code, 
                            # can replace ranking instances with ranked_map[random_elm] to be safe)
                            if sum(num_dances_and_ranking[1:]) == 0 or num_dances_and_ranking[0] == 0: # if their ranking is all 0s, remove them from selection
                                group_copy.remove(dancer_netid)
                                group.remove(dancer_netid)
                                chose_dance = True
                                if num_dances_and_ranking[0] != 0 and sum(num_dances_and_ranking[1:]) == 0:
                                    logger.info("dancer with netid: %s was unable to get all the dances they wanted, with ranking: %s and num_dances_wanted: %s", 
                                                dancer_netid,
                                                num_dances_and_ranking[1:],
                                                num_dances_and_ranking[0])
                                # Possibilities:
                                # more dances ranked than max dances ex: signed up for 5 dances, ranked 4 dances
                                # higher max dance than dances ranked ex: signed up for 3 dances, ranked 4 dances
                                # exactly same number of max dances as dance ranked: signed up for 4 dances, ranked 4 dances
                            else:
                                #print("ranking has non-zeros")
                                highest_pref_index = self.find_smallest_nonzero_idx(num_dances_and_ranking[1:])
                                if (highest_pref_index == -1):
                                    logger.error("ranked_map was improperly formatted, ranked_map: %s", self.ranked_map)

                                if self.dance_list[highest_pref_index].is_full():
                                    num_dances_and_ranking[highest_pref_index + 1] = 0
                                    # REWIND BACK TO PT 1
                                    chose_dance = False
                                    #print("------------------FAV SONG FULL!!!!------------------")
                                else: # dance is not full!
                                    self.dance_list[highest_pref_index].fill_a_spot(dancer_netid)
                                    self.dance_map[dancer_netid].append(self.dance_list[highest_pref_index].get_name())
                                    group_copy.remove(dancer_netid) # remove from current round
                                    #print(ranking)
                                    num_dances_and_ranking[0] -= 1
                                    num_dances_and_ranking[highest_pref_index + 1] = 0 # since you got the song
                                    chose_dance = True
                                    #print("fav song has space!")
            
            # If all groups are empty, then the while loop will end (dancers_left = False)
            # If 1 or more group has dancers, then the while loop will continue (dancers_left = True)
            dancers_left = False
            for group in self.selection_table:
                dancers_left = dancers_left or len(group) != 0

        # Output info about how the data processing went
        dances_info = self.get_dance_info_as_str(self.dance_list)
        num_applied_dancers = str(len(self.ranked_map.keys()))
        num_selected_dancers = str(len(self.dance_map.keys()))
        grand_total_info = f"Number of dancers that applied: {num_applied_dancers}\nNumber of dancers that were selected: {num_selected_dancers}"
        self.append_to_output_file(dances_info)
        self.append_to_output_file(grand_total_info)

    def create_results(self):
        """
        create_results synthesizes the results of the processing and creates the files
        that will be put in a folder for results.
        """

        # find the directory that was pointed to for creating the file path
        results_parent_exists = os.path.exists(self.results_parent_path)
        if not results_parent_exists:
            logger.error("the output directory does not exist...")
            logger.error("creating that directory")
            os.makedirs(self.results_parent_path)
        
        # Create the results folder in the path given by the user (results_parent_path)
        results_path = self.results_parent_path + "/results"
        results_exists = os.path.exists(results_path)
        if not results_exists:
            logger.info("the directory at path %s doesn't exist: creating new results folder and adding files to that folder",
                        results_path)
            os.makedirs(results_path)
        else:
            logger.warning("the directory at path %s already exists: adding new files to that path",
                           results_path)
            logger.warning("adding files to this path may overwrite existing files with same name")
         

        # construct the dataframe
        list_of_dfs = []
        for dance in self.dance_list:
            list_of_dfs.append(pd.DataFrame({dance.get_name() : dance.get_members()}))
        new_df = pd.concat(list_of_dfs, axis=1)

        # create a CSV from the dataframe in the results folder 
        csv_dest = results_path + "/result.csv"
        new_df.to_csv(csv_dest, index=False, encoding='utf-8')

        # Create the output.txt file in the results folder
        output_txt_dest = results_path + "/output.txt"
        with open(output_txt_dest, "w") as f:
            f.write(self.output_txt)

        # Create a README.md 
        readme_txt_dest = results_path + "/READMEFIRST.txt"
        with open(readme_txt_dest, "w") as f:
            result_readme_context = """HI!
- The result.csv file contains all of the dances and the dancers who were selected for that dance.
- The output.txt file has additional information about each dance, as well as information about all dances.
- You'll notice that there is a developer.log file outside of this folder: this is used to debug the program, 
but also contains useful information about what is happening as the program is running.
"""
            f.write(result_readme_context)
        


    def append_to_output_file(self, message):
        self.output_txt = self.output_txt + message + '\n'
    
    def run(self):
        """
        Runs the program.
        
        It receives an input CSV, processes the input, and creates a result folder with 
        the results.
        """
        logger.info("starting to prompt the user")
        self.prompt_user_interactively()
        logger.debug("finished prompting user")
        
        input_ok = self.process_user_input()

        if input_ok:
            logger.info("User input is valid, proceeding to processing input")
            self.preprocess_data()
            self.populate_objects()
            self.process_data()
            self.create_results()
        else:
            logger.warning("User input is not valid")

# # Goal #1: Make a command line tool version for this
# """
# - what would it look like?
# ./dance_map -F filename dance_name_1 dance_1_limit dance_name_2 dance_2_limit dance_name_3 dance_3_limit ...
# or just ./dance_map
# then it asks: what is the name of the first dance? actually nvm this would not be easy to impl
# for variable sized number 


# -> so the steps for using the tool for the command-line tool version
# - 1: make a template for making future google forms for commitment forms (view only, so nobody can modify it)
# - 2: program takes in the google forms results (in the form of google sheets or exported csv file)
# - and spits out a csv file (or even better)
# - 3: view csv file in google forms or other csv viewing tool

# Things the tool needs to do (in order)
# - check parameters: was -F or --filename flag used? If not, throw an error
# - check parameters: is there at least 1 dance and a limit provided? if not, error
# - check parameters: was a limit given for every dance inputted? if not, throw an error
# - check parameters: are the limits numbers, and if so, are they greater than 0? if not throw error
# - check parameters: checks if 'filename' parameter exists and is readable, if not throws an error
# - verification: asks user if there are ___ number of dances, with the following limits ______, and with filename ___, user says yes or no
# - error-checking: were the dances that were inputted actually present in the file columns? if not, error
# - internal error-checking: do two people have the same name? if so error
# - 
# """

# if __name__ == "__main__":
#     print("HEY!")

# interactive_input.Handle_Interactive_Input.cmdloop()