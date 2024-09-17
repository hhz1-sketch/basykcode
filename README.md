# **DANCE-MAP**
Dance-Map is a program that matches dancers to dances using a round-robin algorithm based on the ranking preferences of each dancer and the capacity of each dance. 

## How do I run this project?
There are two ways to run this project:
1. You can download and run the dancemap.exe executable found as a file in this project. A new ```results``` folder should be created in the same folder as the executable!
2. [For people more familiar with programming]: You can clone the repository and run it using a python interpreter (detailed steps below).
    - First, clone this repo by running this in your terminal: ```git clone https://github.com/justin-online/dance-map.git```.
    - Next, enter into this folder by entering ```cd dance-map``` in the terminal.
    - Install the necessary libraries by running ```pip install -r requirements.txt``` in the terminal (this assumes you already have python and pip installed).
    - Finally, run ```python main.py```.
    - Check the ```results``` folder!

## Why does this project exist?
The university dance club BASYK has over 80 dancers participate in each performance cycle. Before this project existed, the club officers would have to manually choose dancers into each dance, which was a tedious process that required multiple hours to do (and there are several performances each school year). The process is also prone to manual error and bias. 

This program offers a solution that removes bias and manual error, while maximizing the number of dancers who get to perform and placing dancers in dances that each dancer wants the most (based on availability and by ranking each dance). It also only takes a moment to setup and run.

## Important considerations:
* Certain column names are expected by the program. These are:
    - ```How many dances do you want to participate in?```
    - ```NET ID```
    - any columns that follow the form: ```Your Ranked Choices [YOUR DANCE NAME HERE]```
* If a dancer ranked a dance with a non-zero value, then the program treats them as having applied to that dance, regardless of whether they said Yes to commit to that dance earlier in the form (this will be changed in a later release).
* Dancers can rank two different dances with the same number, but it will prioritize the left-most dance (example ranking: Power - 3, Run BTS - 3 will mean that in a choice between the two dances, it will attempt to place the dancer in Power first before attempting Run BTS).

## How does it work?
1. The input CSV file is copied and trimmed.
2. The trimmed CSV file is parsed into Python objects.
3. Dancers are separated into "selection groups" based on how many dances they've decided to commit to: 1, 2, 3, or 4+.
4. The round-robin algorithm is run on the selection groups:
    - a random dancer is selected within the first selection group (dancers who have only committed to 1 dance)
    - that dancer is added to their highest preference dance that has space
    - this process continues until everyone in the selection group has been placed in 1 dance (if possible)
    - then, the program moves onto the next selection group and repeats the previous steps
    - when the program reaches the end of the last selection group, the program loops around to the first selection group, and continues again 
    - The program completes when all dancers have been either been placed or all dances have reached capacity
5. The results of the program is outputted in a folder called ```results```.

#### developer todos:
* Validation of ranking: Checking if a dancer commits to a dance, before adding them as an 'applicant' of a dance (if they did commit
but they ranked the dance 0, error... if they didn't commit but ranked the dance non-zero, error...)
* Make a better GUI (customktinker?)
* make a web-based version