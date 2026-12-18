import pygame
import sys
import random
from enum import Enum, auto

PLANT_SIZE = 5
SPEED = 10

class AnimalState(Enum):
    WANDER = auto()
    FLEE = auto()
    FOOD = auto()

class World:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.plants = [[]]
        self.new_plants = []
        self.herbivore = [[]]
        self.new_herbivore = []
        self.carnivore = [[]]
        self.new_carnivore = []
        for i in range(360):
            self.plants.append([pygame.Rect(50*(i%20), 50*int(i/20), 10, 10)])
            self.herbivore.append([pygame.Rect(50*(i%20), 50*int(i/20), 10, 10)])
            self.carnivore.append([pygame.Rect(50*(i%20), 50*int(i/20), 10, 10)])


    def create_carnivore(self):
        for _ in range(0):
            pos_x = random.randint(0, self.width - 5)
            pos_y = random.randint(0, self.height - 5)
            self.carnivore[int(pos_x/50) + 20*int(pos_y/50)].append(Carnivore(int(pos_x/50) + 20*int(pos_y/50), pygame.Vector2(pos_x, pos_y)))

    def create_plants(self):
        for _ in range(2):
            pos_x = random.randint(0, self.width - 5)
            pos_y = random.randint(0, self.height - 5)
            self.plants[int(pos_x/50) + 20*int(pos_y/50)].append(Plant(int(pos_x/50) + 20*int(pos_y/50), pygame.Vector2(pos_x, pos_y)))

    def create_herbivore(self):
        for _ in range(1):
            pos_x = random.randint(0, self.width - PLANT_SIZE)
            pos_y = random.randint(0, self.height - PLANT_SIZE)
            self.herbivore[int(pos_x/50) + 20*int(pos_y/50)].append(Herbivore(int(pos_x/50) + 20*int(pos_y/50), pygame.Vector2(pos_x, pos_y)))

    def update_animal(self, animal, food, new_animal, clas, dt):
        for j in animal:
            for i in j:
                if i.detect_food(food) and i.wander_pos.distance_to(i.pos)<10:
                    i.new_wander(self)
                if i.food in food:
                    if i.reached_food():
                        food[i.food.grid_pos].remove(i.food)
                        i.food = None
                else:
                    i.current_state = AnimalState.WANDER
                    i.food = None
                if i.can_reproduce():
                    i.reproduce()
                    new_animal.append(clas(i.pos + pygame.Vector2(random.randint(0, 20), random.randint(0, 20))))
                i.update(dt)
                if clas == Herbivore:
                    j.remove(i)
                    i.grid_pos = int(i.pos.x/50) + 20*int(i.pos.y/50)
                    self.herbivore[i.grid_pos].append(i)
                if i.die():
                    j.remove(i)
                

        for i in new_animal:
            animal[int(i.pos.x/50) + 20* int(i.pos.y/50)].append(i)
        new_animal.clear()
    
    def update(self, dt):
        for j in self.plants:
            for i in j:
                i.update(dt)
                if i.can_reproduce():
                    i.reproduce()
                    new_pos = pygame.Vector2(random.randint(0, self.width - PLANT_SIZE), random.randint(0, self.height - PLANT_SIZE)) - i.pos
                    new_pos = i.pos + new_pos/random.randint(3, 6)
                    new_plant = Plant(int(new_pos.x/50) + 20*int(new_pos.y/50), new_pos)
                    self.new_plants.append(new_plant)
        for i in self.new_plants:
            self.plants[int(i.pos.x/50) + 20*int(i.pos.y/50)].append(i)
        self.new_plants.clear()

        self.update_animal(self.herbivore, self.plants, self.new_herbivore, Herbivore, dt)
        self.update_animal(self.carnivore, self.herbivore, self.new_carnivore, Carnivore, dt)

    def draw(self, surface):
        surface.fill((35, 65, 40))
        for j in self.plants:
            for i in j:
                pygame.draw.rect(surface, (0, 70, 220), i)
        for j in self.herbivore:
            for i in j:
                pygame.draw.rect(surface, (0, 70, 220), i)
        for j in self.carnivore:
            for i in j:
                pygame.draw.rect(surface, (0, 70, 220), i)

class Organism():
    def __init__(self, grid_pos, pos, size, color, energy, maximum_energy, reproduction_cost, reproduction_minimum):
        self.pos = pygame.Vector2(pos.x, pos.y)
        self.rect = pygame.Rect(pos, size)
        self.color = color
        self.energy = energy
        self.maximum_energy = maximum_energy
        self.reproduction_cost = reproduction_cost
        self.reproduction_minimum = reproduction_minimum
        self.grid_pos = grid_pos

    def can_reproduce(self):
        if self.energy>=self.reproduction_minimum:
            return True
        else:
            return False
        
    def reproduce(self):
        self.energy -= self.reproduction_minimum

class Animal(Organism):
    def __init__(self, grid_pos, pos, size, color, energy, maximum_energy, reproduction_cost, reproduction_minimum, detection_radius, eat_radius, velocity, speed, food, wander_pos, wander_speed, current_state, energy_expended, energy_expended_sprint):
        super().__init__(grid_pos, pos, size, color, energy, maximum_energy, reproduction_cost, reproduction_minimum)
        self.detection_radius = detection_radius
        self.eat_radius = eat_radius
        self.velocity = velocity
        self.speed = speed*SPEED
        self.food = food
        self.wander_pos = wander_pos
        self.wander_speed = wander_speed*SPEED
        self.current_state = current_state
        self.energy_expended = energy_expended*SPEED
        self.energy_expended_sprint = energy_expended_sprint*SPEED

    def update(self, dt):
        if self.current_state == AnimalState.FOOD:
            self.velocity = (self.food.pos - self.pos).normalize()*self.speed
            self.energy_expended_sprint -= self.energy_expended_sprint*dt
        elif self.current_state == AnimalState.WANDER:
            if((self.wander_pos - self.pos).length()>2):
                self.velocity = (self.wander_pos - self.pos).normalize()*self.wander_speed
            self.energy -= self.energy_expended*dt
        self.pos += self.velocity*dt
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

    def detect_food(self, world_plants):
        pos_check = [-1, 1, 20, -20, -19, -21, 19, 21]
        best_dist = self.detection_radius
        for j in pos_check:
            if self.grid_pos + j>359 or self.grid_pos + j<0:
                continue
            else:
                for i in world_plants[self.grid_pos + j]:
                    dist = self.pos.distance_to(i.pos)
                    if dist<self.detection_radius and dist<=best_dist:
                        best_dist = dist
                        self.food = i
                        self.velocity = (i.pos - self.pos).normalize()*self.speed
                        self.current_state = AnimalState.FOOD
        print(best_dist)
        if self.food != None:
            return False
        self.food = None
        self.current_state = AnimalState.WANDER
        return True
    
    def new_wander(self, world):
        self.wander_pos = pygame.Vector2(random.randint(0, world.width), random.randint(0, world.height))
        while((self.wander_pos - self.pos).length()<2):
            self.wander(world)
        self.velocity = (self.wander_pos - self.pos).normalize()*self.wander_speed

    def reached_food(self):
        if self.pos.distance_to(self.food.pos)<self.eat_radius:
            self.energy += self.food.energy
            self.velocity = pygame.Vector2(0, 0)
            self.current_state = AnimalState.WANDER
            return True
        return False

    def die(self):
        if self.energy<=0:
            return True
        return False

class Carnivore(Animal):
    def __init__(self, grid_pos, pos):
        super().__init__(grid_pos, pos, pygame.Vector2(5, 5), (252, 3, 3), 10, 50, 40, 40, 200, 5, pygame.Vector2(0,0), 10, None, pos, 3, AnimalState.WANDER, 0.1, 0.3)

class Plant(Organism):
    def __init__(self, grid_pos, pos):
        super().__init__(grid_pos, pos, pygame.Vector2(PLANT_SIZE, PLANT_SIZE), (0, 230, 50), 1, 30, 20, 20)
        self.growth_rate = 0.01*SPEED

    def update(self, dt):
        self.energy = min(self.maximum_energy, self.energy + self.growth_rate*dt)

class Herbivore(Animal):
    def __init__(self, grid_pos, pos):
        super().__init__(grid_pos, pos, pygame.Vector2(5, 5), (0, 70, 220), 10, 30, 20, 20, 200, 2, pygame.Vector2(0,0), 10, None, pos, 3, AnimalState.WANDER, 0, 0)

def main():
    pygame.init()

    WIDTH = 1000
    HEIGHT = 800
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    world = World(WIDTH, HEIGHT)
    if False:
        world.create_plants()
        world.create_herbivore()
        world.create_carnivore()
    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        dt = clock.tick(60)/1000
        if False:
            world.update(dt)
        world.draw(screen)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()