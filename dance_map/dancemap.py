import csv
from unicodedata import name
import pandas as pd
from collections import defaultdict
import random
import copy
import os
import sys
from dance_map import interactive_input
import logging

logger = logging.getLogger(__name__)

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
    def __init__(self, path_for_generated_files: str = "generated_files", path_for_output_files: str = "output"):
        self.input_handler = interactive_input.Handle_Interactive_Input()
        self.generated_files_path = path_for_generated_files
        self.output_files_path = path_for_output_files

        self.filename = ""
        self.cols = [
            "NET ID",  # all full names are unique: tested by checking for duplicates. len(list) = len(set) = 62
            "How many dances do you want to participate in?"
        ]
        self.dances = []
        self.ranked_map = {}
        self.selection_table = []
        self.dance_list = []
        self.dance_map = defaultdict(list)  # hold the final mapping of dancers to dances      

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
        # print("dances:", self.dances)
        # print("cols:", self.cols)
        return True
        
    # Miscellaneous Functions
    def index_of_min(self, lst):
        """
        index_of_min is a helper function.

        returns index of the minimum value that is greater than 0
        assumes length of list is greater than 0
        assumes at least 1 value in list is > 0
        """
        if len(lst) == 0:
            return "broke"
        min_value = float('inf')
        min_value_index = -1
        for idx in range(len(lst)):
            if lst[idx] > 0 and lst[idx] < min_value:
                min_value = lst[idx]
                min_value_index = idx
        if min_value_index == -1:
            return "broke 2"
        else:
            return min_value_index

    def members_of_dances(self, a_dance_list, do_print=True):
        """
        members_of_dances is a helper function.

        Given a list of dances, prints information about each dance's members 
        (members' names, number of members, total spots)
        Returns list containing number of members in each dance 
        """
        num_members_list = []
        dance_format_str = '''{dance_name} has the following members: {members}
    applied:    {num_applied} dancers applied
    selected:   {num_selected} dancers were selected
    total:      {num_total_spots} total spots'''
        for i in range(len(a_dance_list)):
            dance_name = a_dance_list[i].get_name()
            members = str(a_dance_list[i].get_members())
            num_applied = len(a_dance_list[i].get_applicants())
            num_selected = len(a_dance_list[i].get_members())
            num_total_spots = str(a_dance_list[i].get_total_spots())

            if do_print:
                print_str = dance_format_str.format(
                    dance_name=dance_name,
                    members=members,
                    num_applied=num_applied,
                    num_selected=num_selected,
                    num_total_spots=num_total_spots
                )
                print(print_str)
                
            num_members_list.append(num_selected)
        return num_members_list
    
    def preprocess_data(self):
        """
        preprocess_data reads the csv file, trims the data, and creates an internal
        representation (ranked_map).
        """

        # If the directory where we put these junk csv files doesn't exist, make it
        generated_dir_exists = os.path.exists(self.generated_files_path)
        if not generated_dir_exists:
            os.makedirs(self.generated_files_path)

        # Read the csv file provided by the user.
        df = pd.read_csv(self.filename, index_col=False, usecols=self.cols)[self.cols]
        df = df.dropna()
        file_dest = self.generated_files_path + "/RDT_ranked.csv"
        df.to_csv(file_dest, index=False, encoding='utf-8')

        # read data from CSV file into reader object
        # then, dump reader data into data structure (dictionary)
        with open(file_dest, newline='', encoding="utf-8") as csv_file: 
            reader = csv.reader(csv_file, delimiter=',') 

            # remove header
            row_iterator = iter(reader) 
            next(row_iterator)
            for row in reader: 
                # changes str int to int
                # print(row)
                self.ranked_map[row[0]] = [int(float(x)) for x in row[1:]]

        print(self.ranked_map)

    def populate_objects(self):
        """
        populate_objects populates the other data structures necessary for running
        the placement algorithm (selection_map, ranked_list)
        """
        # task #1: determine number of people committing to each dance
        # total_num_dancers = len(self.ranked_map.keys()) # assuming all names are unique, otherwise there would be fewer keys than dancers
        # for dance in self.dances:
        #     self.pre_dance_list.append(Dance(dance[0], total_num_dancers))

        # # go through ranked_map to see who has committed to what dances
        # for dancer, ranked_list in self.ranked_map.items():
        #     for i in range(1, len(ranked_list)):
        #         if ranked_list[i] > 0: # if someone is interested, they ranked it non-zero
        #             self.pre_dance_list[i - 1].fill_a_spot(dancer)
        # contains number of members in each dance before and after the algorithm

        # task #2: create groups based on number of committed dances (treat 4+ dances as 1 group) 
        # data structure is a list of lists: selection_table
        # UPDATE v2: since members can now rank as many dances as they want while only electing to be in a fewer
        # number of dances than they ranked, we will change grouping based on the number of dances each member 
        # elects to be in (value in the form)

        # todo: change it to be 4+ as 1 group -> 5+ dances as 1 group [since there are 7 dances now]
        for i in range(5): # hard coded for number of selection groups (5)
            self.selection_table.append([])

        for dancer, ranked_list in self.ranked_map.items():
            num_committed = ranked_list[0]
            if num_committed >= 4:
                self.selection_table[4].append(dancer)
            else:
                self.selection_table[num_committed].append(dancer)

        print("selection table: ", self.selection_table) # all working

        # task #3: count number of dancers for each group (based on num of committed dances)
        print("__DANCERS BASED ON COMMITMENTS:__")
        for num_committed in range(len(self.selection_table)): # hard coded s
            if num_committed >= 4:
                print(str(len(self.selection_table[num_committed])) + " dancers have committed to " + str(num_committed) + "+ dances.")
            else:
                print(str(len(self.selection_table[num_committed])) + " dancers have committed to " + str(num_committed) + " dances.")
        print("\n")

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
        dancers_left = True
        while dancers_left:
            for group in self.selection_table:
                #print(group)
                if len(group) != 0: # if the group isnt empty
                    #print("group isn't empty")
                    group_copy = copy.copy(group) # to make sure group_copy doesn't copy same list object
                    # while there are still ppl in the group who haven't chosen
                    while len(group_copy) > 0:
                        random_elm = random.choice(group_copy)


                        #random_elm = group_copy[0] # just temporarily, to test running
                        #print(str(random_elm) + " " + str(ranked_map[random_elm]))

                        # REWIND PT 1 (repeat until dance is chosen)
                        chose_dance = False
                        while not chose_dance:
                            # ranking = ranked_map[random_elm][1:] # update ranking (just for readability in code, 
                            # can replace ranking instances with ranked_map[random_elm] to be safe)
                            if sum(self.ranked_map[random_elm][1:]) == 0 or self.ranked_map[random_elm][0] == 0: # if their ranking is all 0s, remove them from selection
                                group_copy.remove(random_elm)
                                group.remove(random_elm)
                                chose_dance = True
                                #print("ranking is all zeros")
                            else:
                                #print("ranking has non-zeros")
                                highest_pref_index = self.index_of_min(self.ranked_map[random_elm][1:])

                                if self.dance_list[highest_pref_index].is_full():
                                    self.ranked_map[random_elm][highest_pref_index + 1] = 0
                                    # REWIND BACK TO PT 1
                                    chose_dance = False
                                    #print("------------------FAV SONG FULL!!!!------------------")
                                else: # dance is not full!
                                    self.dance_list[highest_pref_index].fill_a_spot(random_elm)
                                    self.dance_map[random_elm].append(self.dance_list[highest_pref_index].get_name())
                                    group_copy.remove(random_elm) # remove from current round
                                    #print(ranking)
                                    self.ranked_map[random_elm][0] -= 1
                                    self.ranked_map[random_elm][highest_pref_index + 1] = 0 # since you got the song
                                    chose_dance = True
                                    #print("fav song has space!")
            
            # If all groups are empty, then the while loop will end (dancers_left = False)
            # If 1 or more group has dancers, then the while loop will continue (dancers_left = True)
            dancers_left = False
            for group in self.selection_table:
                dancers_left = dancers_left or len(group) != 0

        self.members_of_dances(self.dance_list, True)

    def create_results(self):
        """
        create_results synthesizes the results of the processing and outputs a csv file.
        """
        # task 1: important info about how many ppl wanted (and get) to perform
        print("Number of dancers: " + str(len(self.ranked_map.keys())))
        print("Number of selected dancers: " + str(len(self.dance_map.keys())))
        # print(self.before_and_after)

        # TODO: make a function that neatly prints out number of applicants
        # for each dance, and how many got accepted.
        # self.print_before_and_after()

        # task 2: make a csv file for post-mapping
        list_of_dfs = []
        for dance in self.dance_list:
            list_of_dfs.append(pd.DataFrame({dance.get_name() : dance.get_members()}))
        new_df = pd.concat(list_of_dfs, axis=1)

        # Create the folder to hold the output files and add 
        output_dir_exists = os.path.exists(self.output_files_path)
        if not output_dir_exists:
            os.makedirs(self.output_files_path)
        file_dest = self.output_files_path + "/output.csv"
        new_df.to_csv(file_dest, index=False, encoding='utf-8')

        # task 3: make a csv file for pre-mapping
        pre_list_of_dfs = []
        for dance in self.dance_list:
            pre_list_of_dfs.append(pd.DataFrame({dance.get_name() : dance.get_applicants()}))

        pre_new_df = pd.concat(pre_list_of_dfs, axis=1)
        file_dest = self.generated_files_path + "/Pre_Dance_List_Map.csv"

        pre_new_df.to_csv(file_dest, index=False, encoding='utf-8')

        # [DONE] TODO: instead of email address, do full name instead 
        # [DONE] TODO: combine groups 4 - 6 
        # [DONE] TODO: make random by removing comment in STEP 4 [done]
        # [DONE] TODO TODO: for some reason all the dancers only have 1 dance, thats it -> was shallow copy bug
        # [DONE] TODO: create list of ppl who WANTED to get into each dance 
        # [DONE] TODO: create list of ppl who GOT into each dance

        # TODO: error checking
        # - check if any names are identical in the form: this will mess up the dictionary mapping
        # - 

    def run(self):
        """
        run is the heart of the module. It receives an input CSV, creates some
        residual files, processes the input, and returns an output CSV.
        """

        self.prompt_user_interactively()

        # Redirect all output into this file
        f = open('output.txt', 'w')
        sys.stdout = f
        
        input_ok = self.process_user_input()
        if input_ok:
            self.preprocess_data()
            self.populate_objects()
            self.process_data()
            self.create_results()

        # Return the output back to the original stdout file.
        sys.stdout = sys.__stdout__
        f.close()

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