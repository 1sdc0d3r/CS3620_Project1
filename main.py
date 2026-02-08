from multiprocessing import Value
import numpy as np
import math
import random

class Dungeon:
    def __init__(self, name="Rathorns' Crucible", size=5, level=1, room_desc={}):
        self.name = name
        self.size = size
        self.level = level
        # print(np.random.randint(1,10,25))
        ids = np.arange(1, size**2 + 1).reshape(size, size) # 1-25
        # ids= np.random.choice(np.arange(1, size**2+1), size=(size, size), replace=False) # (sample arr, size, no-repeat) random layout
        # ids = np.random.randint(1,)
        room_grid = []
        for r in range(size):
            row = []
            for c in range(size):
                room_id = int(ids[r, c])
                doors = []
                if r > 0:
                    doors.append(int(ids[r - 1, c]))
                if r < size - 1:
                    doors.append(int(ids[r + 1, c]))
                if c > 0:
                    doors.append(int(ids[r, c - 1]))
                if c < size - 1:
                    doors.append(int(ids[r, c + 1]))
                row.append(Room(room_id, room_desc.get(room_id), doors))
            room_grid.append(row)
        self.rooms = np.array(room_grid, dtype=object)

    def intro(self):
        print("*"*25)
        print(f"Welcome to {self.name}. You have awoken dazed with your clothes in tatters. Looking up you see you have been cast down a large hole with no way up. As you stir you start to notice a yellow mist start to come down in a fog from what seems to be coming from the walls. You feel the poison start to soak in through your injuries starting to sap your health. You feel you only have a limited time to escape before your luck runs out...")
        print("*"*25)

class Player:
    def __init__(self, Dungeon, name="Tolkien", hp=100, inventory=None):
        self.name=name
        self.hp = hp
        self.location = Dungeon.rooms[0,2]
        self.inventory = inventory if inventory is not None else []
        self.moves= Dungeon.size* abs(Dungeon.level-5)+Dungeon.size*2
        self.Dungeon = Dungeon
        self.dmg_mul = 1
        # self.luck_mul
        # doors=self.location.doors

    def move(self, room_id):
        if room_id in self.location.doors: #remove later
            row=math.ceil(room_id/d.size)-1
            col=(room_id-1)%d.size
            self.location=self.Dungeon.rooms[row,col]
            # print(self.location)
            self.hp -= 5
            return True

        else:
            print("No door there, try again.")
            return False

    def get_location(self):
        return self.location

    def set_hp(self, amount):
        self.hp += round(amount * self.dmg_mul)

    def get_choices(self):
        door_choices = list(self.location.doors)  # copy
        if self.location.id in (19, 23, 25):
            door_choices.remove(24)
        return f"You see there are {len(self.location.doors)} doors surrounding you, choose a door: {",".join(str(x) for x in door_choices)}: "


class Room:
    def __init__(self, id, desc="", doors=None):
        self.id = id
        self.desc = desc
        self.doors = doors if doors is not None else []
        # self.locked = False
        # self.hidden = False

    def __str__(self):
        return f"Room:{self.id} {self.desc}"


room_desc = {
    1: "A damp stone chamber lit by a flickering torch. The air smells stale.",
    2: "Broken crates lie against the walls near the doors. Nothing moves.",
    3: "Water drips from the ceiling into small puddles. The sound echoes softly.",
    4: "A wide open pit dominates the center of the room. Narrow ledges run along the walls.",  # pit
    5: "A shallow pool of fresh water fills a carved stone basin. The water is clear.",  # fresh water
    6: "Rusty weapons hang on pegs beside each doorway. Most fall apart when touched.",
    7: f"Green poison residue coats the floor between the doors. Breathing feels harder here. Take additional damage each from everything.",  # poison
    8: "Thick cobwebs stretch across the corners of the room. The paths between doors are clear.",
    9: "A taut wire stretches across one doorway at shin height. It is clearly part of a trap.",  # wire trap
    10: "Torn banners hang between the doorways. Dust covers everything.",
    11: "Bones are piled against the walls, leaving clear walking paths. The smell lingers.",
    12: "A cracked stone altar stands off to one side. Dark stains mark the floor around it.",
    13: "Large stone pressure plates are visible in the floor. Avoiding them looks possible if your careful.",  # pressure trap
    14: "Cold air rushes through cracks near the doors. Your torch flickers.",
    15: "Black scorch marks surround the door frames. Fire once swept through here.",
    16: "Fresh water trickles from a stone spout into a basin. It looks safe to drink.",  # fresh water
    17: "Loose gravel crunches underfoot but the floor is intact.",
    18: "A deep pit blocks the center of the room. A narrow stone bridge crosses it.",  # pit
    19: "A large pit lies open near a doorway with large spikes protruding upwards. You see there are a few corpses from previous travelers.",  #jump  pit
    20: "An abandoned campsite sits against one wall. Old bedrolls are neatly folded.",
    21: "The room reeks of something living. Scratches mark the walls near the doors.",
    22: "Several tripwires are strung low across the room. They are easy to see if you watch your step.",  # wire trap
    23: "This wide chamber offers no cover. All doors are clearly visible from the center.",
    24: "Cold air pours in through an open passage ahead. This door leads out.",  # exit
    25: "The room is quiet and empty. The stone here feels older than elsewhere."
}


d = Dungeon(room_desc=room_desc)
player = Player(d) # take name here

d.intro()
running = True
outcome = ""

while (running):
    location_id = player.get_location().id
    print(player.get_location())
    print(f"hp: {player.hp} id:{location_id}")
    if player.hp <= 0:
        running = False
        break
    elif location_id == 24: # exit
        outcome = "You made it to the exit and survived the traps."
        running = False
        break
    elif location_id in (5,16): # fresh water
        choice = input("Would you like to drink the water(y/N?): ")
        if choice in ('y','yes'):
            print(f"You feel the refreshed.")
            player.set_hp(5)
        else: print("Prob a good choice...")
    elif location_id in (4,18): # pit trap
        if random.randint(1,100) <= 50:
            print("You see the damp floor is slick and you slip into the pit taking extra damage.")
            player.set_hp(-15)
            if player.hp <= 0: outcome = "You died in a pit trap."
    elif location_id == 7: #poison room
        player.dmg_mul += .15
    elif location_id in (9, 22): # wire trap
        rand = random.randint(1,100)
        if (rand <= 75):
            darts = random.randint(1,5)
            if (player.hp <= 50):
                print("Although you had seen the wire, you set off the trap due to your weakened state.")
            else:
                print(f"You see the wire but it was too late...")
            player.set_hp(-5*darts)
            if player.hp <= 0: outcome = "You died of dart injuries."
            print(f"Take damage as you get hit by {darts} darts.")
        else:
            print("You carefully step over the wires.")
    elif location_id == 13: # pressure trap
        rand = random.randint(1,100)
        if(rand <= 10):
            print(f"As you carefully step around the trap, you set off another more hidden pressure trap. A fist comes from the wall knocking you off your feet, taking additional damage you fall onto the primary trap.")
            player.set_hp(-10)
            player.dmg_mul+=5
        if rand <= 60:
            print("As you step around the trap you loose your footing falling on the trap.\nAs the tile compresses, a gas hisses from around the steams filling the room with poison once again. You are loosing health more quickly now.")
            player.dmg_mul+=15
        if player.hp <= 0: outcome = "You died of poisoning from the trap."


    elif location_id==19: # pit -> exit(24)
        choice = input(f"Try to make the perilous leap across to doorway 24 (y/N)?")
        if choice in ('y', 'yes'): #? choice.includes('y')
            rand = random.randint(1,round(50+player.hp/2))
            if (rand <= 20):
                print("You made the jump, barely clearing the pit.")
                player.move(24)
            else:
                print("You didn't quite make it across and fall to your demise.")
                player.set_hp(-100)
                if player.hp <= 0: outcome = "You fell to your demise."
            continue

    choice=""
    while choice not in player.location.doors:
        try:
            choice = int(input(player.get_choices())) # fix wrong input
        except ValueError:
            print("Not valid, try again.")
            choice=""

    player.move(choice)
    if player.hp <= 0: outcome = "You died of poisoning."


    # while int(choice) not in player.location.doors:
    #     # print(f"Not a valid choice. Choose: {",".join(str(x) for x in player.location.doors)}: ")

    #     choice = int(input(player.get_choices()))




def save_outcome():
    with open("adventure_outcomes.txt", "a") as f:
        f.write(f"{outcome}\n")
    f.close()
def read_outcomes():
    with open("adventure_outcomes.txt", 'r') as f:
        print(f.read())
    f.close

save_outcome()
read_outcomes()
