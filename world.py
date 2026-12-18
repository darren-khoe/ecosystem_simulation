import pygame
import sys
import random
from enum import Enum, auto

PLANT_SIZE = 5

class AnimalState(Enum):
    WANDER = auto()
    FLEE = auto()
    FOOD = auto()

class World:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.plants = []
        self.new_plants = []
        self.herbivore = []
        self.new_herbivore = []
        self.carnivore = []
        self.new_carnivore = []

    def create_carnivore(self):
        for _ in range(5):
            self.carnivore.append(Carnivore(pygame.Vector2(random.randint(0, self.width - 5), random.randint(0, self.height - 5))))

    def create_plants(self):
        for _ in range(80):
            self.plants.append(Plant(pygame.Vector2(random.randint(0, self.width - PLANT_SIZE), random.randint(0, self.height - PLANT_SIZE))))

    def create_herbivore(self):
        for _ in range(40):
            self.herbivore.append(Herbivore(pygame.Vector2(random.randint(0, self.width - PLANT_SIZE), random.randint(0, self.height - PLANT_SIZE))))

    def update_animal(self, animal, food, new_animal, clas, dt):
        for i in animal:
            if i.detect_food(food) and i.wander_pos.distance_to(i.pos)<10:
                i.new_wander(self)
            if i.food in food:
                if i.reached_food():
                    food.remove(i.food)
                    i.food = None
            else:
                i.current_state = AnimalState.WANDER
                i.food = None
            if i.can_reproduce():
                i.reproduce()
                new_animal.append(clas(i.pos + pygame.Vector2(random.randint(0, 20), random.randint(0, 20))))
            if i.die():
                animal.remove(i)
            i.update(dt)

        for i in new_animal:
            animal.append(i)
        new_animal.clear()
    
    def update(self, dt):
        for i in self.plants:
            i.update(dt)
            if i.can_reproduce():
                i.reproduce()
                new_pos = pygame.Vector2(random.randint(0, self.width - PLANT_SIZE), random.randint(0, self.height - PLANT_SIZE)) - i.pos
                new_plant = Plant(i.pos + new_pos/random.randint(3, 6))
                self.new_plants.append(new_plant)
        for i in self.new_plants:
            self.plants.append(i)
        self.new_plants.clear()

        self.update_animal(self.herbivore, self.plants, self.new_herbivore, Herbivore, dt)
        self.update_animal(self.carnivore, self.herbivore, self.new_carnivore, Carnivore, dt)

    def draw(self, surface):
        surface.fill((35, 65, 40))
        for i in self.plants:
            pygame.draw.rect(surface, i.color, i.rect)
        for i in self.herbivore:
            pygame.draw.rect(surface, i.color, i.rect)
        for i in self.carnivore:
            pygame.draw.rect(surface, i.color, i.rect)

class Organism():
    def __init__(self, pos, size, color, energy, maximum_energy, reproduction_cost, reproduction_minimum):
        self.pos = pygame.Vector2(pos.x, pos.y)
        self.rect = pygame.Rect(pos, size)
        self.color = color
        self.energy = energy
        self.maximum_energy = maximum_energy
        self.reproduction_cost = reproduction_cost
        self.reproduction_minimum = reproduction_minimum

    def can_reproduce(self):
        if self.energy>=self.reproduction_minimum:
            return True
        else:
            return False
        
    def reproduce(self):
        self.energy -= self.reproduction_minimum

class Animal(Organism):
    def __init__(self, pos, size, color, energy, maximum_energy, reproduction_cost, reproduction_minimum, detection_radius, eat_radius, velocity, speed, food, wander_pos, wander_speed, current_state, energy_expended):
        super().__init__(pos, size, color, energy, maximum_energy, reproduction_cost, reproduction_minimum)
        self.detection_radius = detection_radius
        self.eat_radius = eat_radius
        self.velocity = velocity
        self.speed = speed
        self.food = food
        self.wander_pos = wander_pos
        self.wander_speed = wander_speed
        self.current_state = current_state
        self.energy_expended = energy_expended

    def update(self, dt):
        if self.current_state == AnimalState.FOOD:
            self.velocity = (self.food.pos - self.pos).normalize()*self.speed
        elif self.current_state == AnimalState.WANDER:
            if((self.wander_pos - self.pos).length()>2):
                self.velocity = (self.wander_pos - self.pos).normalize()*self.wander_speed
        self.pos += self.velocity*dt
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        self.energy -= self.energy_expended*dt

    def detect_food(self, world_plants):
        best_dist = self.detection_radius
        for i in world_plants:
            dist = self.pos.distance_to(i.pos)
            if dist<self.detection_radius and dist<=best_dist:
                best_dist = dist
                self.food = i
                self.velocity = (i.pos - self.pos).normalize()*self.speed
                self.current_state = AnimalState.FOOD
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
    def __init__(self, pos):
        super().__init__(pos, pygame.Vector2(5, 5), (252, 3, 3), 10, 50, 40, 40, 200, 5, pygame.Vector2(0,0), 100, None, pos, 30, AnimalState.WANDER, 3)

class Plant(Organism):
    def __init__(self, pos):
        super().__init__(pos, pygame.Vector2(PLANT_SIZE, PLANT_SIZE), (0, 230, 50), 1, 30, 20, 20)
        self.growth_rate = 17

    def update(self, dt):
        self.energy = min(self.maximum_energy, self.energy + self.growth_rate*dt)

class Herbivore(Animal):
    def __init__(self, pos):
        super().__init__(pos, pygame.Vector2(5, 5), (0, 70, 220), 10, 30, 20, 20, 200, 2, pygame.Vector2(0,0), 100, None, pos, 30, AnimalState.WANDER, 3)

def main():
    pygame.init()

    WIDTH = 1000
    HEIGHT = 700
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    world = World(WIDTH, HEIGHT)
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

        world.update(dt)
        world.draw(screen)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()