# P11 - Creature Index (Pokedex-style)
# AI-generated practice example. Write your own code for the review.

# Each number is a position in a creature's list, starting at 0.
NO, NAME, TYPE, HP, ATTACK, DEFENCE, SPEED, NEXT = range(8)
STATS = ["HP", "Attack", "Defence", "Speed"]
BEATS = {"Fire": "Grass", "Water": "Fire", "Grass": "Water",
         "Electric": "Water", "Rock": "Fire"}
TEAM_LIMIT = 6
MAX_STAT = 999
creatures = {}
team = []

def damage(attack, defence, strong):
    hit = max(1, attack - defence // 2)
    if strong:
        hit = hit * 2
    return hit

def ask(prompt, options=None):
    while True:
        text = input(prompt).strip()
        if not text or "|" in text:
            print("Enter a value without the | character.")
        elif options is not None and text not in options:
            print("Choose from:", ", ".join(options))
        else:
            return text

def valid_stat(text):
    try:
        return text.isdigit() and 1 <= int(text) <= MAX_STAT
    except ValueError:
        return False

def read_rows(filename):
    rows = []
    try:
        with open(filename) as file:
            for line in file:
                rows.append(line.strip().split("|"))
    except FileNotFoundError:
        return []
    return rows

def load():
    for row in read_rows("creatures.txt"):
        if len(row) != 8 or row[TYPE] not in BEATS or not row[NO].isdigit():
            continue
        valid = True
        for value in row[HP:NEXT]:
            if not valid_stat(value):
                valid = False
        if valid:
            creatures[row[NO]] = row
    for row in read_rows("team.txt"):
        no = row[0]
        if no in creatures and no not in team and len(team) < TEAM_LIMIT:
            team.append(no)

def save():
    with open("creatures.txt", "w") as file:
        for no in creatures:
            print("|".join(creatures[no]), file=file)
    with open("team.txt", "w") as file:
        for no in team:
            print(no, file=file)

def previous(no):
    for key in creatures:
        if creatures[key][NEXT] == no:
            return key
    return "-"

def chain(no):
    path = []
    while no in creatures and no not in path:
        path.append(no)
        no = creatures[no][NEXT]
    return path

def read_creature(no):
    name = ask("Name: ")
    kind = ask("Type (Fire, Water, Grass, Electric, Rock): ", BEATS)
    row = [no, name, kind]
    for stat in STATS:
        value = ask(f"{stat} (1-{MAX_STAT}): ")
        while not valid_stat(value):
            value = ask(f"Enter a whole number from 1 to {MAX_STAT}: ")
        row.append(value)
    while True:
        target = ask("Evolves into which number? Use - for none: ")
        if target == "-":
            break
        if target not in creatures:
            print("Add that creature first, or use - and edit later.")
        elif no in chain(target) or previous(target) not in ["-", no]:
            print("That would make a loop or give a creature two previous forms.")
        else:
            break
    row.append(target)
    creatures[no] = row
    save()

def add():
    no = ask("New creature number: ")
    while not no.isdigit() or no.strip("0") == "" or no in creatures:
        no = ask("Enter an unused positive number: ")
    read_creature(no)

def edit():
    no = ask("Number to edit: ", creatures)
    print("Current record:", " | ".join(creatures[no]))
    read_creature(no)

def delete():
    no = ask("Number to delete: ", creatures)
    if ask(f"Delete {creatures[no][NAME]}? (y/n): ", ["y", "n"]) == "y":
        del creatures[no]
        if no in team:
            team.remove(no)
        for key in creatures:
            if creatures[key][NEXT] == no:
                creatures[key][NEXT] = "-"
        save()

def search():
    query = ask("Name, number or type (* for all): ").lower()
    print("No | Name | Type | HP | Attack | Defence | Speed | EvolvesTo")
    found = False
    for no in creatures:
        row = creatures[no]
        if query in ["*", no, row[NAME].lower(), row[TYPE].lower()]:
            print(" | ".join(row))
            found = True
    if not found:
        print("No match.")

def pick_two():
    first = ask("First number: ", creatures)
    second = ask("Second number: ", creatures)
    while first == second:
        second = ask("Choose a different number: ", creatures)
    return creatures[first], creatures[second]

def compare():
    a, b = pick_two()
    total_a = total_b = 0
    print("Stat", a[NAME], b[NAME])
    for i in range(len(STATS)):
        print(STATS[i], a[HP + i], b[HP + i])
        total_a += int(a[HP + i])
        total_b += int(b[HP + i])
    print("Total", total_a, total_b)
    if total_a > total_b:
        print("Higher total:", a[NAME])
    elif total_b > total_a:
        print("Higher total:", b[NAME])
    else:
        print("Equal totals.")

def evolution():
    no = ask("Creature number: ", creatures)
    path = chain(no)
    parent = previous(no)
    while parent != "-" and parent not in path:
        path = [parent] + path
        parent = previous(parent)
    names = []
    for key in path:
        names.append(creatures[key][NAME])
    print(" -> ".join(names))

def battle():
    a, b = pick_two()
    if int(b[SPEED]) > int(a[SPEED]):
        a, b = b, a
    print(f"Battle: {a[NAME]} ({a[TYPE]}) vs {b[NAME]} ({b[TYPE]})")
    # Temporary HP keeps the original records unchanged.
    hp_a = int(a[HP])
    hp_b = int(b[HP])
    turn = 1
    while True:
        strong = BEATS[a[TYPE]] == b[TYPE]
        hit = damage(int(a[ATTACK]), int(b[DEFENCE]), strong)
        hp_b = max(0, hp_b - hit)
        message = ""
        if strong:
            message = " (super effective)"
        print(f"Turn {turn}: {a[NAME]} attacks for {hit}{message}. {b[NAME]} HP: {hp_b}")
        if hp_b == 0:
            print(f"{b[NAME]} fainted. Winner: {a[NAME]} in {turn} turns")
            break
        # Switch the attacker and defender, including their remaining HP.
        a, b = b, a
        hp_a, hp_b = hp_b, hp_a
        turn += 1

def build_team():
    print("Current team:", " ".join(team))
    print("Enter - to clear the team or 0 to go back.")
    while True:
        text = ask(f"Enter up to {TEAM_LIMIT} numbers separated by spaces: ")
        if text == "0":
            return
        numbers = text.split()
        if text == "-":
            numbers = []
        if len(numbers) > TEAM_LIMIT:
            print("Too many creatures.")
            continue
        chosen = []
        for no in numbers:
            if no not in creatures or no in chosen:
                print("Unknown or repeated number:", no)
                break
            chosen.append(no)
        if len(chosen) == len(numbers):
            team[:] = chosen
            save()
            print("Team saved:", " ".join(team))
            return

def main():
    load()
    print("P11 Creature Index. Choose 4 then * to list all creatures.")
    while True:
        print("\n1 Add   2 Edit   3 Delete   4 Search / filter / list")
        print("5 Compare   6 Evolution   7 Battle   8 Team   0 Exit")
        choice = ask("Choice: ", ["0", "1", "2", "3", "4", "5", "6", "7", "8"])
        if choice == "0":
            break
        elif choice == "1":
            add()
        elif not creatures:
            print("Add a creature first.")
        elif choice in ["5", "7"] and len(creatures) < 2:
            print("Add a second creature first.")
        elif choice == "2":
            edit()
        elif choice == "3":
            delete()
        elif choice == "4":
            search()
        elif choice == "5":
            compare()
        elif choice == "6":
            evolution()
        elif choice == "7":
            battle()
        elif choice == "8":
            build_team()

main()
