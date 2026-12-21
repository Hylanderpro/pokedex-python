# P11 Creature Index - AI practice example
# Each creature is a list. These are its eight positions, from 0 to 7.
NO, NAME, TYPE, HP, ATTACK, DEFENCE, SPEED, NEXT = range(8)
STATS = ["HP", "Attack", "Defence", "Speed"]
BEATS = {"Fire":"Grass", "Water":"Fire", "Grass":"Water", "Electric":"Water", "Rock":"Fire"}
TEAM_LIMIT = 6
MAX_NUMBER = 999
dex = {}
team = []

def load():
    try:
        with open("creatures.txt") as file:
            for line in file:
                row = line.strip().split("|")
                if len(row) == 8 and row[TYPE] in BEATS:
                    dex[row[NO]] = row
        with open("team.txt") as file:
            for line in file:
                no = line.strip()
                if no in dex and no not in team and len(team) < TEAM_LIMIT:
                    team.append(no)
    except FileNotFoundError:
        return

def save():
    with open("creatures.txt", "w") as file:
        for no in dex:
            print("|".join(dex[no]), file=file)
    with open("team.txt", "w") as file:
        for no in team:
            print(no, file=file)

def ask(prompt, choices=None):
    while True:
        text = input(prompt).strip()
        if not text or "|" in text:
            print("Enter a value without |.")
        elif choices is not None and text not in choices:
            print("Choose from:", " ".join(choices))
        else:
            return text

def number(prompt):
    while True:
        text = ask(prompt)
        try:
            if text.isdigit() and 1 <= int(text) <= MAX_NUMBER:
                return text
        except ValueError:
            pass
        print("Enter a number from 1 to", MAX_NUMBER)

def chain(no):
    path = []
    while no in dex and no not in path:
        path.append(no)
        no = dex[no][NEXT]
    return path

def add_or_edit():
    no = number("Number (use an existing number to edit): ")
    if no in dex:
        print("Editing", dex[no][NAME])
        if ask("Continue? y/n: ", ["y", "n"]) == "n":
            return
    name = ask("Name: ")
    kind = ask("Type (Fire, Water, Grass, Electric, Rock): ", BEATS)
    row = [no, name, kind]
    for stat in STATS:
        row.append(number(stat + ": "))
    target = ask("Evolves to (number or -): ")
    while target != "-" and (target not in dex or no in chain(target)):
        target = ask("Use an existing number without a loop, or -: ")
    row.append(target)
    dex[no] = row
    save()

def delete():
    no = ask("Delete which number? ", dex)
    if ask("Confirm delete? y/n: ", ["y", "n"]) == "n":
        return
    del dex[no]
    if no in team:
        team.remove(no)
    for key in dex:
        if dex[key][NEXT] == no:
            dex[key][NEXT] = "-"
    save()

def search():
    word = ask("Name, number, type or * for all: ").lower()
    found = False
    for no in dex:
        row = dex[no]
        if word in ["*", no, row[NAME].lower(), row[TYPE].lower()]:
            print(" | ".join(row))
            found = True
    if not found:
        print("No match.")

def compare(a, b):
    print("Stat", a[NAME], b[NAME])
    total_a = total_b = 0
    for i in range(4):
        print(STATS[i], a[HP + i], b[HP + i])
        total_a += int(a[HP + i])
        total_b += int(b[HP + i])
    print("Total", total_a, total_b)
    if total_a == total_b: print("Tie")
    if total_a > total_b: print("Higher total:", a[NAME])
    if total_b > total_a: print("Higher total:", b[NAME])

def evolution():
    no = ask("Number: ", dex)
    path = chain(no)
    for key in dex:
        other = chain(key)
        if no in other and len(other) > len(path):
            path = other
    for key in path:
        print(key, dex[key][NAME])

def battle(a, b):
    # Make copies so a battle cannot change the saved HP.
    a = a.copy()
    b = b.copy()
    if int(b[SPEED]) > int(a[SPEED]):
        a, b = b, a
    turn = 1
    while True:
        hit = max(1, int(a[ATTACK]) - int(b[DEFENCE]) // 2)
        if BEATS[a[TYPE]] == b[TYPE]:
            hit = hit * 2
            print("Super effective!")
        b[HP] = max(0, int(b[HP]) - hit)
        print("Turn", turn, a[NAME], "hits for", hit, "-", b[NAME], "HP:", b[HP])
        if b[HP] == 0:
            print("Winner:", a[NAME])
            break
        a, b = b, a
        turn += 1

def change_team():
    print("Team:", " ".join(team))
    no = ask("Number to add or remove: ", dex)
    if no in team:
        team.remove(no)
    elif len(team) < TEAM_LIMIT:
        team.append(no)
    else:
        print("Team full.")
    save()
    print("Team:", " ".join(team))

def main():
    load()
    while True:
        print("\n1 Add/edit  2 Delete  3 Search  4 Compare  5 Evolution  6 Battle  7 Team  0 Exit")
        choice = ask("Choice: ", ["0","1","2","3","4","5","6","7"])
        if choice == "0": break
        elif choice == "1": add_or_edit()
        elif not dex: print("Add a creature first.")
        elif choice == "2": delete()
        elif choice == "3": search()
        elif choice == "5": evolution()
        elif choice == "7": change_team()
        elif len(dex) < 2: print("Add a second creature first.")
        else:
            a = ask("First number: ", dex)
            b = ask("Second number: ", dex)
            while a == b:
                b = ask("Choose a different number: ", dex)
            if choice == "4": compare(dex[a], dex[b])
            else: battle(dex[a], dex[b])

main()
