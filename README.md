# **DANCE-MAP**

> **Hi, I'm Justin Lee!** This is dance-map, the program I've designed in my 2nd year at Rice University for the dance club BASYK. It matches dancers to dances using a randomized round-robin algorithm based on the ranking preferences of each dancer and the capacity of each dance. This was the first time I designed and implemented a solution to a real-world problem.

### How to RUN

What you'll need:
- A code editor, such as VSCode (download: https://code.visualstudio.com/)
- Git installed on your computer (download: https://git-scm.com/downloads)
- Python installed on your computer (download: https://www.python.org/downloads/)
- Python libraries installed (download: type in terminal "python -m pip install pandas" and press enter (don't include the quotation marks))

1. Open your Terminal app
3. Copy and paste in the following line and press enter:
git clone https://github.com/justin-online/dance-map.git
This will clone a copy of this program as a folder called "dance-map" into the folder that you currently are in.
4. Open VS Code and press "open folder". Then, select the folder that was just cloned.
5. From Google sheets, download the commitment form responses as a .csv file (Comma Separated Values)
6. Move that commitment form CSV file into the same folder that was cloned ("dance-map")
7. On line 123, change the name of the target file (pd.read_csv("REPLACE THE FILE NAME HERE"))
8. On line 101, where it says COLS, this is an array of the names of the columns that will be extracted from the form responses. Replace the names of the "Your Ranked Dances..." to reflect the column names of the file you want to use.
9. On line 114, change the names of the dances to be right. And the number next to them as well (this is the max capacity of that dance!)
10. Type in the terminal this command: "py dance_map.py" and press enter (don't include the quotes)
11. Go to google sheets, create a new sheet, and import the file Dance_List_Map.csv into it. The end.

### Read on if you'd like to know more!

### Explanation of project

I designed this program because the club that I partially administrated, BASYK, has over 100 signups each performance cycle, and matching dancers to dances each cycle manually (and there are multiple cycles a year!) would take many, many hours to do. Additionally, the process would be prone to error and bias (ex: giving friends first pick). I realized this was a good opportunity to apply my CS skills to a real-world problem that I cared about. So after several discussions with the head director, I clarified the intended solution: a program that maximizes the number of dancers who get to perform and maximizes dancer satisfaction (measured using their ranked preferences of dances). 

After brainstorming and examining several potential designs (such as using random probability distributions or flow graphs), I decided on a round-robin algorithm that uses some randomization.

### Here's how it works:

1. The input CSV file is copied and trimmed.
2. The trimmed CSV file is parsed into Python objects.
3. Dancers are separated into "selection groups" based on how many dances they've decided to commit to: 1, 2, 3, or 4+.
4. The round-robin algorithm is run on the selection groups:
    - a random dancer is selected within the first selection group (dancers who have only committed to 1 dance)
    - that dancer is added to their highest preference dance that has space, if possible
    - this process continues until everyone in the selection group has been placed in 1 dance (if possible)
    - then, the program moves onto the next selection group and repeats the previous steps, if possible
    - when the program reaches the end of the last selection group, the program loops around to the first selection group, and continues again (skipping selection groups where all dancers have already been placed into all of their dances)
    - The program completes when all dancers have been either been placed or all dances have reached capacity
5. The result of the program is outputted in a csv file called Dance_List_Map, where each column contains a dance's name and its selected members.

### Important considerations:

* For an input to be valid, each dancer must not rank different dances with the same non-zero value (ex of invalid input: Power - 1, Cheers - 1) (ex of valid input: Power - 1, Cheers - 2, Run BTS - 0, Fire - 0)
* This program assumes that each person's name is unique when it creates the Python dictionary mapping (potentially problematic)

### Ways to improve this program:

* Using more object-oriented programming principles to organize the code (ex: encapsulating dancer info into an object, functions that can be called in a main function)
*  Addressing the potential sources of bugs by handling the currently invalid input values