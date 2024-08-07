import csv
from unicodedata import name
import pandas as pd
from collections import defaultdict
import random
import copy
import sys
import cmd
import os
from .interactive_input import Handle_Interactive_Input as input_handler

# ----------------------------------------------------------
# STEP 0: HELPER FXNS
# ----------------------------------------------------------

class Dance:
    def __init__(self, name_, total_spots_):
        # initialized with all empty spots
        self.name = name_
        self.total_spots = total_spots_
        self.spots_remaining = total_spots_
        self.members = []
    
    def is_full(self):
        return self.spots_remaining <= 0

    def fill_a_spot(self, elm):
        # if you are trying to fill a spot when dance is full, big no no
        if not self.is_full(): # has space
            self.spots_remaining -= 1
            self.members.append(elm)
        # this means you are trying to add to a full dance... returns error
        else:
            print("fill_a_spot error!!!!")
            print("remaining spots: " + str(self.spots_remaining))
            print("tried to add " + str(self.members))
    
    def get_name(self):
        return self.name
    
    def get_members(self):
        return self.members
    
    def get_total_spots(self):
        return self.total_spots

"""
class Dancer:
    def __init__(self, name, num_dances, ranking):
        self.name = name
        self.num_dances = num_dances
        self.ranking = ranking
    
    def get_name(self):
        return self.name

    def get_num_dances(self):
        return self.num_dances

    def get_ranking(self):
        return self.ranking
"""

class DanceMap:

    # Create DanceMap instance (which contains an input_handler object)
    def __init__(self, generated_dir):
        self.input_handler = input_handler()
        self.generated_dir_name = generated_dir

        self.filename = ""
        self.cols = [
            "NET ID",  # all full names are unique: tested by checking for duplicates. len(list) = len(set) = 62
            "How many dances do you want to participate in?"
        ]
        self.pre_dance_list = []
        self.dances = []
        self.ranked_map = {}
        self.selection_table = []
        self.dance_list = []
        self.before_and_after = {}
        self.dance_map = defaultdict(list)  # hold the final mapping of dancers to dances 
        

    """
    prompt_user_interactively prompts the user using the terminal to
    input information, retrieving the user's input CSV file, desired dances, 
    and the limit for each dance.
    """
    def prompt_user_interactively(self):
        self.input_handler.cmdloop()

    def process_user_input(self):
        name_and_limits = self.input_handler.dance_name_and_limits
        self.filename = self.input_handler.filename
        print("process_user_input:", self.filename)
        # This should never happen: invalid input
        if ((len(name_and_limits) % 1) == 1):
            print("ERROR: user input is formatted incorrectly")
            return
        
        # Build the col and dance lists
        col_str = "Your Ranked Choices [{dance_name}]"
        for idx in range(int(len(name_and_limits) / 2)):
            dance_name = name_and_limits[2 * idx]
            dance_limit = name_and_limits[2 * idx + 1]
            self.dances.append((dance_name, dance_limit))
            self.cols.append(col_str.format(dance_name=dance_name))
        
        # debug purposes
        print("dances:", self.dances)
        print("cols:", self.cols)
        
    # Miscellaneous Functions
    """
    returns index of the minimum value that is greater than 0
    assumes length of list is greater than 0
    assumes at least 1 value in list is > 0
    """
    def index_of_min(self, lst):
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

    """
    Given a list of dances, prints information about each dance's members 
    (members' names, number of members, total spots)
    Returns list containing number of members in each dance 
    """
    def members_of_dances(self, a_dance_list, do_print=True):
        num_members_list = []
        for i in range(len(a_dance_list)):
            num_members = len(a_dance_list[i].get_members())
            if do_print:
                print(a_dance_list[i].get_name() + " has the following members: " + str(a_dance_list[i].get_members()))
                print("total: " + str(len(a_dance_list[i].get_members())) 
                + " dancers out of " + str(a_dance_list[i].get_total_spots()) + " total spots\n")
            num_members_list.append(num_members)
        return num_members_list
    
    """
    preprocess_data reads the csv file, trims the data, and creates an internal
    representation
    """
    def preprocess_data(self):

        # If the directory where we put these junk csv files doesn't exist, make it
        generated_dir_exists = os.path.exists(self.generated_dir_name)
        if not generated_dir_exists:
            os.makedirs(self.generated_dir_name)

        # Read the csv file provided by the user.
        df = pd.read_csv(self.filename, index_col=False, usecols=self.cols)[self.cols]
        df = df.dropna()
        file_dest = self.generated_dir_name + "/RDT_ranked.csv"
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
                print(row)
                self.ranked_map[row[0]] = [int(float(x)) for x in row[1:]]

        print(self.ranked_map)

    def populate_objects(self):
        # ----------------------------------------------------------
        # STEP 2: CONSTRUCTING OTHER DATA STRUCTURES USING THE DATA
        # ----------------------------------------------------------
        # OUTDATED for v2: since most people will be ranking choices without actually committing,
        # aka giving a dance a non-zero value in the ranking, it means almost nothing if they rank it

        # task #1: determine number of people committing to each dance
        total_num_dancers = len(self.ranked_map.keys()) # assuming all names are unique, otherwise there would be fewer keys than dancers
        for dance in self.dances:
            self.pre_dance_list.append(Dance(dance[0], total_num_dancers))

        # go through ranked_map to see who has committed to what dances
        for dancer, ranked_list in self.ranked_map.items():
            for i in range(1, len(ranked_list)):
                if ranked_list[i] > 0: # if someone is interested, they ranked it non-zero
                    self.pre_dance_list[i - 1].fill_a_spot(dancer)

        # contains number of members in each dance before and after the algorithm
        self.before_and_after["before"] = self.members_of_dances(self.pre_dance_list, False)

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

        print(self.selection_table) # all working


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

    def process_data(self):
        # ----------------------------------------------------------
        # STEP 3: RUNNING THE ALGORITHM
        # ----------------------------------------------------------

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

        self.before_and_after["after"] = self.members_of_dances(self.dance_list, True)

    def create_results(self):
        # ----------------------------------------------------------
        # STEP 4: SYNTHESIZING RESULTS
        # ----------------------------------------------------------

        # task 1: important info about how many ppl wanted (and get) to perform
        print("Number of dancers: " + str(len(self.ranked_map.keys())))
        print("Number of selected dancers: " + str(len(self.dance_map.keys())))
        print(self.before_and_after)

        # task 2: make a csv file for post-mapping
        list_of_dfs = []
        for dance in self.dance_list:
            list_of_dfs.append(pd.DataFrame({dance.get_name() : dance.get_members()}))

        new_df = pd.concat(list_of_dfs, axis=1)
        file_dest = "Dance_List_Map.csv"
        new_df.to_csv(file_dest, index=False, encoding='utf-8')

        # task 3: make a csv file for pre-mapping
        pre_list_of_dfs = []
        for dance in self.pre_dance_list:
            pre_list_of_dfs.append(pd.DataFrame({dance.get_name() : dance.get_members()}))

        pre_new_df = pd.concat(pre_list_of_dfs, axis=1)
        file_dest = self.generated_dir_name + "/Pre_Dance_List_Map.csv"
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

    """
    run is the heart of the module. It receives an input CSV, creates some
    residual files, processes the input, and returns an output CSV.
    """
    def run(self):
        self.prompt_user_interactively()
        self.process_user_input()
        self.preprocess_data()
        self.populate_objects()
        self.process_data()
        self.create_results()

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