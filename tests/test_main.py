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

logger = logger.getLogger(__name__)

class TestMain(unittest.TestCase):
  @patch('sys.stdout', new_callable=io.StringIO)
  @patch('builtins.input', side_effect=[
    "tests/test_inputs/Commitment Form for CYPHER Dancers (Responses) - Form Responses 1.csv\n", 
    "Pick It Up (feat. A$AP Rocky) - Famous Dex & Sicko Mode - Travis Scott (Han and Alondra)\n", "10\n", 
    "The Hydra & Antifragile - Le Sserafim (Nasha and Amanda)\n", "10\n",
    "Pick Me - Produce 48 (Sora)\n", "10\n",
    "PRETTY U - Seventeen (Maiana)\n", "10\n", 
    "2 Baddies - NCT 127 (Alina and Jennifer)\n", "10\n", 
    "Run BTS - BTS (Myritney and Cindy)\n", "10\n",
    "Perm - Bruno Mars (Karen)\n", "10000\n",
    "\n",
    "CONFIRM\n"
  ])
  def test_basic_usecase(self, mock_input, mock_output):
    dancemap_runner = dancemap.DanceMap(path_for_result_files='tests')
    dancemap_runner.run()

    # for each dance (each column), go through the netids of that dance
    #   for each netid in that dance
    #     look up that net_id in the original CSV
    #     check if that net_id had ranked that dance with a non-zero value or not
    #     if it did, great. if it didn't, that's an error so assert error

    # First, get dataframes from both CSVs (input and result)
    result_df = pd.read_csv("tests/results/result.csv") 
    original_responses_df = pd.read_csv("tests/test_inputs/Commitment Form for CYPHER Dancers (Responses) - Form Responses 1.csv", 
                                       index_col="NET ID")
    

    # Iterate through each dance in result.csv, and verify that each NETID selected 
    # for that dance has ranked that dance non-zero in the original csv
    dance_names_list = result_df.columns.tolist()
    result_df = result_df.transpose() # to make it easier to iterate through net_ids
    result_df_values = result_df.values
    for dance_name_idx in range(len(dance_names_list)):
      for net_id in result_df_values[dance_name_idx]:
        # Ignore NAN net ID values.
        if pd.isna(net_id):
          continue
        
        # Find the value at that row and column in the dance and verify it was ranked non-zero
        # if user ranked it 0 but they were selected in that dance, that's an issue
        dance_col_name = f"Your Ranked Choices [{dance_names_list[dance_name_idx]}]"
        dance_rank = original_responses_df.loc[net_id, dance_col_name]
        logger.debug("at location net_id: %s, dance name: %s, user ranked it %s", 
                     net_id,
                     dance_col_name, 
                     dance_rank)
        self.assertNotEqual(dance_rank, 0, "User should not have ranked it 0")

  # Question: are the file paths always relative to the user running it, not relative to the path
  # of the file itself?
  # answer: yes.
    
