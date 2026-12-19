import pygame
import sys
import random
from enum import Enum, auto

PLANT_SIZE = 5
SPEED = 10
PLANT_NUM = 800
PLANT_GROWTH_RATE = 12.5
HERBIVORE_NUM = 15
HERBIVORE_SPEED = 10
CARNIVORE_NUM = 5
CARNIVORE_SPEED = 11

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
        self.world_rect = pygame.Rect(0, 0, width, height)
        self.dead_herbivore = []
        self.dead_carnivore = []

    def reset(self):
        self.plants.clear()
        self.new_plants.clear()
        self.herbivore.clear()
        self.new_herbivore.clear()
        self.carnivore.clear()
        self.new_carnivore.clear()
        self.dead_carnivore.clear()
        self.dead_herbivore.clear()

    def start(self):
        self.create_carnivore()
        self.create_herbivore()
        self.create_plants()

    def create_carnivore(self):
        for _ in range(CARNIVORE_NUM):
            self.carnivore.append(Carnivore(pygame.Vector2(random.randint(0, self.width - 5), random.randint(0, self.height - 5))))

    def create_plants(self):
        for _ in range(320):
            self.plants.append([])
        for _ in range(PLANT_NUM):
            new_pos = pygame.Vector2(random.randint(0, self.width - PLANT_SIZE), random.randint(0, self.height - PLANT_SIZE))
            new_grid_pos = int(new_pos.x/50) + 20*int(new_pos.y/50)
            self.plants[new_grid_pos].append(Plant(new_pos))

    def create_herbivore(self):
        for _ in range(HERBIVORE_NUM):
            self.herbivore.append(Herbivore(pygame.Vector2(random.randint(0, self.width - PLANT_SIZE), random.randint(0, self.height - PLANT_SIZE))))

    def update_carnivore(self, dt):
        for i in self.carnivore:
            i.update(dt)
            if i.detect_food(self.herbivore) and i.wander_pos.distance_to(i.pos)<10:
                i.new_wander(self)
            if i.food in self.herbivore:
                if i.reached_food():
                    self.herbivore.remove(i.food)
                    i.food = None
            else:
                i.current_state = AnimalState.WANDER
                i.food = None
            if i.can_reproduce() and (len(self.carnivore) + len(self.new_carnivore)<400 or True):
                i.reproduce()
                self.carnivore.append(Carnivore(i.pos + pygame.Vector2(random.randint(0, 20), random.randint(0, 20))))
            if i.die():
                self.dead_carnivore.append(i)
        for i in self.dead_carnivore:
            self.carnivore.remove(i)
        self.dead_carnivore.clear()
        for i in self.new_carnivore:
            self.carnivore.append(i)
        self.new_carnivore.clear()

    def update_herbivore(self, dt):
        for i in self.herbivore:
            i.update(dt)
            if i.detect_food(self.plants) and i.wander_pos.distance_to(i.pos)<10:
                i.new_wander(self)
            if i.food in self.plants[i.grid_pos]:
                if i.reached_food():
                    self.plants[i.grid_pos].remove(i.food)
                    i.food = None
            else:
                i.current_state = AnimalState.WANDER
                i.food = None
            if i.can_reproduce() and (len(self.herbivore) + len(self.new_herbivore)<600 or True):
                i.reproduce()
                self.new_herbivore.append(Herbivore(i.pos + pygame.Vector2(random.randint(0, 20), random.randint(0, 20))))
            if i.die():
                self.dead_herbivore.append(i)
        for i in self.dead_herbivore:
            self.herbivore.remove(i)
        self.dead_herbivore.clear()
        for i in self.new_herbivore:
            self.herbivore.append(i)
        self.new_herbivore.clear()

    def update(self, dt):
        for j in self.plants:
            for i in j:
                grids_check = [0, -1, 1, 20, -20, -19, -21, 19, 21]
                grid_pos_i = int(i.pos.x/50) + 20*int(i.pos.y/50)
                density = len(self.plants[grid_pos_i]) + 1
                i.growth_rate = i.growth_rate/density
                i.update(dt)
                if i.can_reproduce() and (sum(len(row) for row in self.plants) + len(self.new_plants)<2000 or True):
                    i.reproduce()
                    new_pos = pygame.Vector2(random.randint(0, self.width - PLANT_SIZE), random.randint(0, self.height - PLANT_SIZE)) - i.pos
                    new_scaled_pos = i.pos + new_pos/random.randint(3, 6)
                    new_plant = Plant(new_scaled_pos)
                    self.new_plants.append(new_plant)
                i.growth_rate = i.growth_rate*density
        for i in self.new_plants:
            self.plants[int(i.pos.x/50) + 20*int(i.pos.y/50)].append(i)
        self.new_plants.clear()

        self.update_herbivore(dt)
        self.update_carnivore(dt)

    def draw(self, surface):
        surface.set_clip(self.world_rect)
        surface.fill((35, 65, 40))
        for j in self.plants:
            for i in j:
                pygame.draw.rect(surface, i.color, i.rect)
        for i in self.herbivore:
            pygame.draw.rect(surface, i.color, i.rect)
        for i in self.carnivore:
            pygame.draw.rect(surface, i.color, i.rect)
        surface.set_clip(None)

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
        self.energy -= self.reproduction_cost

class Animal(Organism):
    def __init__(self, pos, size, color, energy, maximum_energy, reproduction_cost, reproduction_minimum, detection_radius, eat_radius, velocity, speed, food, wander_pos, wander_speed, current_state, energy_expended):
        super().__init__(pos, size, color, energy, maximum_energy, reproduction_cost, reproduction_minimum)
        self.detection_radius = detection_radius
        self.eat_radius = eat_radius
        self.velocity = velocity
        self.speed = speed*SPEED
        self.food = food
        self.wander_pos = wander_pos
        self.wander_speed = wander_speed*SPEED
        self.current_state = current_state
        self.energy_expended = energy_expended*SPEED

    def update(self, dt):
        if self.current_state == AnimalState.FOOD:
            if (self.food.pos - self.pos).length()>2:
                self.velocity = (self.food.pos - self.pos).normalize()*self.speed
        elif self.current_state == AnimalState.WANDER:
            if((self.wander_pos - self.pos).length()>2):
                self.velocity = (self.wander_pos - self.pos).normalize()*self.wander_speed
        self.pos += self.velocity*dt
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        self.energy -= self.energy_expended*dt

    def new_wander(self, world):
        self.wander_pos = pygame.Vector2(random.randint(0, world.width), random.randint(0, world.height))
        if (self.wander_pos - self.pos).length()>2:
            self.velocity = (self.wander_pos - self.pos).normalize()*self.wander_speed
        else:
            self.new_wander(world)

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
        super().__init__(pos, pygame.Vector2(5, 5), (252, 3, 3), 10, 50, 40, 40, 200, 5, pygame.Vector2(0,0), CARNIVORE_SPEED, None, pos, 3, AnimalState.WANDER, 0.5)
    def detect_food(self, world_plants):
        best_dist = self.detection_radius
        for i in world_plants:
            dist = self.pos.distance_to(i.pos)
            if dist<self.detection_radius and dist<=best_dist:
                best_dist = dist
                self.food = i
                if (i.pos - self.pos).length()>2:
                    self.velocity = (i.pos - self.pos).normalize()*self.speed
                    self.current_state = AnimalState.FOOD
        if self.food != None:
            return False
        self.food = None
        self.current_state = AnimalState.WANDER
        return True

class Plant(Organism):
    def __init__(self, pos):
        super().__init__(pos, pygame.Vector2(PLANT_SIZE, PLANT_SIZE), (0, 230, 50), 1, 30, 20, 20)
        self.growth_rate = PLANT_GROWTH_RATE*SPEED

    def update(self, dt):
        self.energy = min(self.maximum_energy, self.energy + self.growth_rate*dt)

class Herbivore(Animal):
    def __init__(self, pos):
        super().__init__(pos, pygame.Vector2(5, 5), (0, 70, 220), 10, 30, 15, 15, 200, 2, pygame.Vector2(0,0), HERBIVORE_SPEED, None, pos, 3, AnimalState.WANDER, 0.3)
        self.grid_pos = 0

    def detect_food(self, world_plants):
        grids_check = [0, 1, -1, 20, -20, -2, 2, -21, -19, 19, 21]
        best_dist = self.detection_radius
        self_grid_pos = int(self.pos.x/50) + 20*int(self.pos.y/50)
        for j in grids_check:
            if self_grid_pos + j<320 and self_grid_pos + j>=0:
                for i in world_plants[self_grid_pos + j]:
                    dist = self.pos.distance_to(i.pos)
                    if dist<self.detection_radius and dist<=best_dist:
                        best_dist = dist
                        self.food = i
                        self.grid_pos = self_grid_pos + j
                        if (i.pos - self.pos).length()>2:
                            self.velocity = (i.pos - self.pos).normalize()*self.speed
                            self.current_state = AnimalState.FOOD
        if self.food != None:
            return False
        self.food = None
        self.current_state = AnimalState.WANDER
        return True
        
class Interface:
    def __init__(self, width, height, x, y):
        self.width = width
        self.height = height
        self.x = x
        self.y = y

    def draw(self, surface):
        pygame.draw.rect(surface, (255, 255, 255), (self.x, self.y, self.width, self.height))

class Button:
    def __init__(self, x, y, width, height, font, color, text, surface):
        self.color = color
        self.font = font
        self.rect = pygame.Rect(x, y, width, height)
        self.text = font.render(text, True, (0, 0, 0))
        self.text_rect = self.text.get_rect(center=self.rect.center)
        self.playing = False
        self.surface = surface

    def draw(self):
        if self.playing:
            self.text = self.font.render("STOP", True, (0, 0, 0))
            self.color = (245, 66, 66)
        else:
            self.text = self.font.render("START", True, (0, 0, 0))
            self.color = (66,245,99)
        self.text_rect = self.text.get_rect(center=self.rect.center)
        pygame.draw.rect(self.surface , self.color, self.rect)
        self.surface.blit(self.text, self.text_rect)
        pygame.display.flip()

    def pressed(self, event, world):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.rect.collidepoint(event.pos):
                    self.playing = not self.playing
                    self.draw()
                    if self.playing:
                        world.start()
                    else:
                        world.reset()

class Slider:
    def __init__(self, x, y, width, minimum, maximum, value):
        self.x = x
        self.y = y
        self.width = width
        self.minimum = minimum
        self.maximum = maximum
        self.value = value
        self.dragging = False

    def get_pos(self):
        pos = (self.value - self.minimum)/(self.maximum - self.minimum)*self.width
        return pos

    def get_value(self, mouse_x):
        value = (mouse_x - self.x)/self.width
        value = max(0, min(1, value))

        self.value = self.minimum + value*(self.maximum-self.minimum)

    def draw(self, surface):
        handle_x

def main():
    pygame.init()

    WIDTH = 1300
    HEIGHT = 800
    WORLD_WIDTH = 1000
    WORLD_HEIGHT = 800
    font = pygame.font.SysFont(None, 75)
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    world = World(WORLD_WIDTH, WORLD_HEIGHT)
    interface = Interface(300, 800, 1000, 0)
    play = Button(1000, 0, 300, 100, font, (66, 245, 99), "START", screen)
    interface.draw(screen)
    play.draw()

    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            play.pressed(event, world)
        
        dt = clock.tick(60)/1000
        world.update(dt)
        world.draw(screen)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()