"""
Blackbox testing for the entire application.
"""

import unittest
from unittest.mock import patch

import io
from dance_map import dancemap
import pandas as pd
import numpy as np
import logger
import collections

logger = logger.getLogger(__name__)

class TestDance_Map(unittest.TestCase):
    
  def verify_dancers_in_right_dance(self, result_df, original_responses_df):
    """
    Helper fxn that checks if every dancer selected in result_df has actually 
    signed up for that dance.
    """

    # Iterate through each dance in result.csv, and verify that each NETID selected 
    # for that dance has ranked that dance non-zero in the original csv
    dance_names_list = result_df.columns.tolist()
    result_df = result_df.transpose() # to make it easier to iterate through net_ids
    result_df_values = result_df.values
    logger.debug("names of dances: %s:", dance_names_list)
    logger.debug("results dataframe: %s", result_df_values)
    for dance_name_idx in range(len(dance_names_list)):
      # Make sure a dancer isn't in the same dance twice.
      # TODO: self.assertEqual(result_df_values[dance_name_idx].count(net_id), 1)
      
      for net_id in result_df_values[dance_name_idx]:
        # Ignore NAN net ID values.
        if pd.isna(net_id):
          continue
        
        # Find the value at that row and column in the dance and verify it was ranked non-zero
        # ex: if user ranked it 0 but they were selected in that dance, that's an issue
        dance_col_name = f"Your Ranked Choices [{dance_names_list[dance_name_idx]}]"
        dance_rank = original_responses_df.loc[net_id, dance_col_name]
        logger.debug("at location net_id: %s, dance name: %s, user ranked it %s", 
                     net_id,
                     dance_col_name, 
                     dance_rank)
        self.assertNotEqual(dance_rank, 0, "User should not have ranked it 0")

  def verify_dancers_in_right_num_dances(self, result_df, original_responses_df):
    result_df = result_df.transpose() # to make it easier to iterate through net_ids
    result_df_values = result_df.values

    # Count the number of dances each dancer is in.
    count_netids = collections.defaultdict(int)
    for row in result_df_values:
      for net_id in row:
        if pd.isna(net_id):
          continue
        count_netids[net_id] += 1
    
    # For each dancer, check if the number of dances they are actually in is less than 
    # the number of dances they signed up for
    
    for net_id, num_occurrences in count_netids.items():
      max_dances = original_responses_df.loc[net_id, "How many dances do you want to participate in?"]
      logger.debug("dancer with netid: %s is in %s dances <= %s (number of dances they signed up for)",
                   net_id,
                   num_occurrences,
                   max_dances)
      self.assertLessEqual(num_occurrences, max_dances)

  # @patch('sys.stdout', new_callable=io.StringIO)
  # @patch('builtins.input', side_effect=[
  #   "tests/test_inputs/Commitment Form for CYPHER Dancers (Responses) - Form Responses 1.csv\n", 
  #   "Pick It Up (feat. A$AP Rocky) - Famous Dex & Sicko Mode - Travis Scott (Han and Alondra)\n", "10\n", 
  #   "The Hydra & Antifragile - Le Sserafim (Nasha and Amanda)\n", "10\n",
  #   "Pick Me - Produce 48 (Sora)\n", "10\n",
  #   "PRETTY U - Seventeen (Maiana)\n", "10\n", 
  #   "2 Baddies - NCT 127 (Alina and Jennifer)\n", "10\n", 
  #   "Run BTS - BTS (Myritney and Cindy)\n", "10\n",
  #   "Perm - Bruno Mars (Karen)\n", "10000\n",
  #   "\n",
  #   "CONFIRM\n"
  # ])


  def test_less_space_than_dancers(self):
    with patch(
      'builtins.input', 
      side_effect=[
        "tests/test_inputs/Commitment Form for CYPHER Dancers (Responses) - Form Responses 1.csv\n", 
        "Pick It Up (feat. A$AP Rocky) - Famous Dex & Sicko Mode - Travis Scott (Han and Alondra)\n", "10\n", 
        "The Hydra & Antifragile - Le Sserafim (Nasha and Amanda)\n", "10\n",
        "Pick Me - Produce 48 (Sora)\n", "10",
        "PRETTY U - Seventeen (Maiana)\n", "10\n", 
        "2 Baddies - NCT 127 (Alina and Jennifer)\n", "10\n", 
        "Run BTS - BTS (Myritney and Cindy)\n", "10\n",
        "Perm - Bruno Mars (Karen)\n", "10\n",
        "\n",
        "CONFIRM\n"
      ]
    ):
      logger.info("Starting test_less_space_than_dancers")
      dancemap_runner = dancemap.DanceMap(path_for_result_files='tests')
      logger.info("dancemap_runner: %s", dancemap_runner)
      dancemap_runner.run()

      # First, get dataframes from both CSVs (input and result)
      result_df = pd.read_csv("tests/results/result.csv") 
      original_responses_df = pd.read_csv("tests/test_inputs/Commitment Form for CYPHER Dancers (Responses) - Form Responses 1.csv", 
                                          index_col="NET ID")
      
      self.verify_dancers_in_right_dance(result_df, original_responses_df)
      
      self.verify_dancers_in_right_num_dances(result_df, original_responses_df)

      logger.info("test_less_space_than_dancers is finished!")

  def test_more_space_than_dancers(self):
    with patch(
      'builtins.input', 
      side_effect=[
        "tests/test_inputs/Commitment Form for CYPHER Dancers (Responses) - Form Responses 1.csv\n", 
        "Pick It Up (feat. A$AP Rocky) - Famous Dex & Sicko Mode - Travis Scott (Han and Alondra)\n", "1000\n", 
        "The Hydra & Antifragile - Le Sserafim (Nasha and Amanda)\n", "1000\n",
        "Pick Me - Produce 48 (Sora)\n", "1000\n",
        "PRETTY U - Seventeen (Maiana)\n", "1000\n", 
        "2 Baddies - NCT 127 (Alina and Jennifer)\n", "1000\n", 
        "Run BTS - BTS (Myritney and Cindy)\n", "1000\n",
        "Perm - Bruno Mars (Karen)\n", "1000\n",
        "\n",
        "CONFIRM\n"
      ]
    ):
      logger.info("Starting test_more_space_than_dancers")
      dancemap_runner = dancemap.DanceMap(path_for_result_files='tests')
      logger.info("dancemap_runner: %s", dancemap_runner)
      dancemap_runner.run()

      # First, get dataframes from both CSVs (input and result)
      result_df = pd.read_csv("tests/results/result.csv") 
      original_responses_df = pd.read_csv("tests/test_inputs/Commitment Form for CYPHER Dancers (Responses) - Form Responses 1.csv", 
                                        index_col="NET ID")
      
      self.verify_dancers_in_right_dance(result_df, original_responses_df)
      
      self.verify_dancers_in_right_num_dances(result_df, original_responses_df)

      logger.info("test_more_space_than_dancers is finished!")

  # Question: are the file paths always relative to the user running it, not relative to the path
  # of the file itself?
  # answer: yes.

  def test_more_and_less_space_than_dancers(self):
    with patch(
      'builtins.input', 
      side_effect=[
        "tests/test_inputs/Commitment Form for CYPHER Dancers (Responses) - Form Responses 1.csv\n", 
        "Pick It Up (feat. A$AP Rocky) - Famous Dex & Sicko Mode - Travis Scott (Han and Alondra)\n", "10\n", 
        "The Hydra & Antifragile - Le Sserafim (Nasha and Amanda)\n", "10\n",
        "Pick Me - Produce 48 (Sora)\n", "10\n",
        "PRETTY U - Seventeen (Maiana)\n", "10\n", 
        "2 Baddies - NCT 127 (Alina and Jennifer)\n", "50\n", 
        "Run BTS - BTS (Myritney and Cindy)\n", "50\n",
        "Perm - Bruno Mars (Karen)\n", "50\n",
        "\n",
        "CONFIRM\n"
      ]
    ):
      logger.info("Starting test_more_and_less_space_than_dancers")
      dancemap_runner = dancemap.DanceMap(path_for_result_files='tests')
      logger.info("dancemap_runner: %s", dancemap_runner)
      dancemap_runner.run()

      # First, get dataframes from both CSVs (input and result)
      result_df = pd.read_csv("tests/results/result.csv") 
      original_responses_df = pd.read_csv("tests/test_inputs/Commitment Form for CYPHER Dancers (Responses) - Form Responses 1.csv", 
                                        index_col="NET ID")
      
      self.verify_dancers_in_right_dance(result_df, original_responses_df)
      
      self.verify_dancers_in_right_num_dances(result_df, original_responses_df)

      logger.info("test_more_and_less_space_than_dancers is finished!")
    
