# **DANCE-MAP**

> **Hi, I'm Justin Lee!** This is dance-map, the program I've designed in my 2nd year at Rice University for the dance club BASYK. It matches dancers to dances using a randomized round-robin algorithm based on the ranking preferences of each dancer and the capacity of each dance. This was the first time I got to fully design and implement a solution to an interesting real-world problem, and it was so rewarding when I finally got it to work!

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
* This program assumes that each name is unique when it creates the Python dictionary mapping (potentially problematic)

### Ways to improve this program:

* Using more object-oriented programming principles to organize the code (ex: encapsulating dancer info into an object, functions that can be called in a main function)
*  Addressing the potential sources of bugs by handling the currently invalid input values

Thanks for reading! :)