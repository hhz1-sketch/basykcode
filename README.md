# **DANCE-MAP**
Dance-Map is a program that matches dancers to dances using a round-robin algorithm based on the ranking preferences of each dancer and the capacity of each dance.

### How to RUN

What you need to do:

### Explanation of project

I designed this program because BASYK has over 70 signups each performance cycle, and matching dancers to dances each cycle manually (and there are multiple cycles a year!) would take many hours to do. Additionally, the process would be prone to error and bias (ex: giving friends first pick). After several discussions with the head director, I clarified the intended solution: a program that maximizes the number of dancers who get to perform and prioritizes placing dancers in dances that dancers wants the most (based on how they ranked each dance in order of priority). 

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
* This program relies on unique net ids when it creates the Python dictionary mapping

### Ways to improve this program:
* Adding some randomness (there is randomness already)
* Addressing the potential sources of bugs by handling the currently invalid input values

### developer todos:
* biggest code issue (not feature issue): need to make it easier to write to a file like results.txt or something...
maybe i should just have a results phase at the end of the interactive_input thing that displays that idk
* biggest thing:
    - make a 'results' folder
    - make it contain 4 things: 1 - result.csv, 2 - output.txt, 3 - developer.log, 4 - README.txt
    - include text for readme.txt...
    - maybe it will contain generated files? nah nobody cares about the generated files tho
* Validation of ranking: Checking if a dancer commits to a dance, before adding them as an 'applicant' of a dance (if they did commit
but they ranked the dance 0, error... if they didn't commit but ranked the dance non-zero, error...)
* make new name for dance_list_map
* make a default directory place for generated files to be placed
* make it more clear that output.txt is a log for the user to view (maybe call it output.log)
* generated_dir should not be called generated_dir, that's a bad name bruh idk...
* complete the testing
* update the README instructions so that they are not so confusing as of right now
* stop using this weird clean_copy folder that has a dance_map folder inside of it, that's weird
