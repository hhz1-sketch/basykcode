"""
Blackbox testing for the entire application.
"""

import unittest
from unittest.mock import patch
import io
from dance_map import dancemap

class TestMain(unittest.TestCase):
  
  @patch('sys.stdout', new_callable=io.StringIO)
  @patch('builtins.input', side_effect=[
    "input_csv\Commitment Form for CYPHER Dancers (Responses) - Form Responses 1.csv\n", 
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
    # with patch('builtins.input', side_effect=['tests/Template Responses.csv', 'quit']):
    dancemap_runner = dancemap.DanceMap("tests/generated_dir")
    dancemap_runner.run()

    # We want to check every netid in Dance_List_Map.csv (honestly need a better name than that)
    # and verify that they in fact did sign up for the dance that they got selected into (checking the csv
    # input_csv\Commitment Form for CYPHER Dancers (Responses) - Form Responses 1.csv).
    # That would be a good test.