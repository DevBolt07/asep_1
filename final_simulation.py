import pygame
import sys
import random
from enum import Enum

# Initialize Pygame
pygame.init() 
                                     
# Screen settings
screen_width = 800
screen_height = 600                           
screen = pygame.display.set_mode((screen_width, screen_height))     
pygame.display.set_caption("Traffic Signal Simulation with Broad Lanes")

# Colors
black = (0, 0, 0)   
white = (255, 255, 255)
red = (255, 0, 0)
green = (0, 255, 0)    
yellow = (255, 255, 0)                      
grey = (169, 169, 169)  
dark_green = (34, 139, 34)
light_red = (255, 100, 100)                           
light_blue = (173, 216, 230)  
emergency_red = (220, 20, 60)
emergency_lane_color = (128, 128, 128)  # Grey color for emergency lane

# Car settings
car_width = 20          
car_height = 40                                
car_speed_range = (0.5, 1.5)
car_gap = 60  
min_distance = 50  

# Emergency vehicle settings
emergency_speed = 2.0
emergency_vehicle_width = car_width + 10
emergency_vehicle_height = car_height + 10

# Broader road width
road_width = 240  # Increased from 200

# Lane positions (updated for broader roads with dual lanes)
lanes = {
    # Down direction lanes
    'down_1': screen_width // 2 - 80,
    'down_2': screen_width // 2 - 40,
    'down_emergency': screen_width // 2 - 110,  # Emergency lane for downward traffic
    
    # Up direction lanes
    'up_1': screen_width // 2 + 40,
    'up_2': screen_width // 2 + 80,
    'up_emergency': screen_width // 2 + 110,    # Emergency lane for upward traffic
    
    # Right direction lanes
    'right_1': screen_height // 2 - 80,
    'right_2': screen_height // 2 - 40,
    'right_emergency': screen_height // 2 - 110, # Emergency lane for rightward traffic
    
    # Left direction lanes
    'left_1': screen_height // 2 + 40,
    'left_2': screen_height // 2 + 80,
    'left_emergency': screen_height // 2 + 110   # Emergency lane for leftward traffic
}

# Emergency button
emergency_button = pygame.Rect(10, 10, 200, 40)

class Direction(Enum):
    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"

class EmergencyVehicle(pygame.sprite.Sprite):
    def __init__(self, x, y, direction):
        super().__init__()
        self.original_image = pygame.Surface((emergency_vehicle_width, emergency_vehicle_height))
        self.original_image.fill(emergency_red)
        self.image = self.original_image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.direction = direction
        self.speed = emergency_speed
        self.active = True

    def rotate_image(self, angle):
        self.image = pygame.transform.rotate(self.original_image, angle)
        self.rect = self.image.get_rect(center=self.rect.center)

    def update(self):
        if self.active:
            if self.direction == Direction.DOWN:
                self.rect.y += self.speed
                self.rotate_image(180)
            elif self.direction == Direction.UP:
                self.rect.y -= self.speed
                self.rotate_image(0)
            elif self.direction == Direction.RIGHT:
                self.rect.x += self.speed
                self.rotate_image(-90)
            elif self.direction == Direction.LEFT:
                self.rect.x -= self.speed
                self.rotate_image(90)

            # Check if vehicle has left the screen
            if (self.rect.top > screen_height or self.rect.bottom < 0 or 
                self.rect.left > screen_width or self.rect.right < 0):
                self.active = False

    def draw(self, screen):
        if self.active:
            # Draw flashing effect
            if pygame.time.get_ticks() % 1000 < 500:
                pygame.draw.rect(screen, white, self.rect, 3)
            screen.blit(self.image, self.rect)

class TrafficLight:
    def __init__(self, position, orientation):
        self.position = position
        self.orientation = orientation
        self.state = "red"
        self.stopped_cars = 0
        # Initialize with default countdown, will be set properly by controller
        self.countdown = 0
        self.font = pygame.font.Font(None, 36)
        self.light_radius = 15
        self.light_spacing = 35
        self.box_width = 40
        self.box_height = 120
        self.emergency_mode = False

    def is_green(self):
        return self.state == "green"

    def set_state(self, state):
        if self.state != state:
            self.state = state
            if state == "green":
                # Generate random timing between 10 and 25 seconds
                self.countdown = random.randint(10, 25)

    def draw(self):
        # Draw black box for traffic light
        box_x = self.position[0] - self.box_width // 2
        box_y = self.position[1] - self.box_height // 2
        pygame.draw.rect(screen, black, (box_x, box_y, self.box_width, self.box_height))

        red_color = red if self.state == "red" else (100, 0, 0)
        yellow_color = yellow if self.state == "yellow" else (100, 100, 0)
        green_color = green if self.state == "green" else (0, 100, 0)

        center_x = self.position[0]
        positions = [
            (center_x, box_y + 25),  # Red
            (center_x, box_y + 60),  # Yellow
            (center_x, box_y + 95)   # Green
        ]

        draw_order = [red_color, yellow_color, green_color]
        for pos, color in zip(positions, draw_order):
            pygame.draw.circle(screen, color, pos, self.light_radius)

        if self.state == "green":
            timer_pos = (box_x + self.box_width + 5, box_y)
            pygame.draw.rect(screen, light_blue, (*timer_pos, 30, 40))
            timer_text = self.font.render(str(self.countdown), True, black)
            timer_rect = timer_text.get_rect(center=(timer_pos[0] + 15, timer_pos[1] + 20))
            screen.blit(timer_text, timer_rect)
            
        # Display the number of waiting vehicles
        waiting_pos = (box_x - 40, box_y)
        pygame.draw.rect(screen, light_blue, (*waiting_pos, 40, 40))
        waiting_text = self.font.render(str(self.stopped_cars), True, black)
        waiting_rect = waiting_text.get_rect(center=(waiting_pos[0] + 20, waiting_pos[1] + 20))
        screen.blit(waiting_text, waiting_rect)

class Car(pygame.sprite.Sprite):
    def __init__(self, x, y, direction, lane_number=1):
        super().__init__()
        self.original_image = pygame.Surface((car_width, car_height))
        self.original_image.fill(random.choice([(50, 50, 50), (70, 70, 70), (90, 90, 90)]))
        self.image = self.original_image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.direction = direction
        self.lane_number = lane_number  # Track which lane the car is in (1 or 2)
        self.speed = random.uniform(*car_speed_range)
        self.in_intersection = False 
        self.crossed_intersection = False
        self.is_stopped = False

    def rotate_image(self, angle):
        self.image = pygame.transform.rotate(self.original_image, angle)
        self.rect = self.image.get_rect(center=self.rect.center)

    def update(self, traffic_lights, cars):
        light_index = self.get_relevant_light()
        traffic_light = traffic_lights[light_index]
        should_stop = self.should_stop(traffic_light, cars)
        
        if should_stop:
            if not self.is_stopped:
                self.is_stopped = True
                traffic_light.stopped_cars += 1
        else:
            if self.is_stopped:
                self.is_stopped = False
                traffic_light.stopped_cars = max(0, traffic_light.stopped_cars - 1)

        if not should_stop or self.in_intersection or self.crossed_intersection:
            self.move()

    def should_stop(self, traffic_light, cars):
        if self.crossed_intersection:
            return False
        if not traffic_light.is_green() and not self.in_intersection:
            return True
        for car in cars:
            if car != self:
                if self.is_in_same_lane(car):
                    if self.is_too_close(car):
                        return True
        return False

    def is_in_same_lane(self, other_car):
        if self.direction == other_car.direction and self.lane_number == other_car.lane_number:
            if self.direction == Direction.UP or self.direction == Direction.DOWN:
                return abs(self.rect.centerx - other_car.rect.centerx) < car_width
            else:  # LEFT or RIGHT
                return abs(self.rect.centery - other_car.rect.centery) < car_height
        return False

    def is_too_close(self, other_car):
        if self.direction in [Direction.UP, Direction.DOWN]:
            if self.direction == Direction.DOWN:
                return (other_car.rect.centery > self.rect.centery and 
                        other_car.rect.centery - self.rect.centery < min_distance)
            else:
                return (other_car.rect.centery < self.rect.centery and 
                        self.rect.centery - other_car.rect.centery < min_distance)
        else:
            if self.direction == Direction.RIGHT:
                return (other_car.rect.centerx > self.rect.centerx and 
                        other_car.rect.centerx - self.rect.centerx < min_distance)
            else:
                return (other_car.rect.centerx < self.rect.centerx and 
                        self.rect.centerx - other_car.rect.centerx < min_distance)

    def move(self):
        if not self.in_intersection and self.is_at_intersection():
            self.in_intersection = True
            self.crossed_intersection = False

        self.move_straight()

        if self.in_intersection and not self.is_at_intersection():
            self.in_intersection = False
            self.crossed_intersection = True

    def move_straight(self):
        if not self.is_stopped:
            if self.direction == Direction.DOWN:
                self.rect.y += self.speed
                self.rotate_image(180)
            elif self.direction == Direction.UP:
                self.rect.y -= self.speed
                self.rotate_image(0)
            elif self.direction == Direction.RIGHT:
                self.rect.x += self.speed
                self.rotate_image(-90)
            elif self.direction == Direction.LEFT:
                self.rect.x -= self.speed
                self.rotate_image(90)

        if self.rect.top > screen_height:
            self.rect.bottom = 0
            self.crossed_intersection = False
        elif self.rect.bottom < 0:
            self.rect.top = screen_height
            self.crossed_intersection = False
        elif self.rect.left > screen_width:
            self.rect.right = 0
            self.crossed_intersection = False
        elif self.rect.right < 0:
            self.rect.left = screen_width
            self.crossed_intersection = False

    def is_at_intersection(self):
        # Broader intersection area for the larger road
        return (screen_width // 2 - road_width//2 <= self.rect.centerx <= screen_width // 2 + road_width//2 and
                screen_height // 2 - road_width//2 <= self.rect.centery <= screen_height // 2 + road_width//2)

    def get_relevant_light(self):
        if self.direction == Direction.DOWN:
            return 0
        elif self.direction == Direction.UP:
            return 1
        elif self.direction == Direction.LEFT:
            return 2
        else:
            return 3

    def draw(self, screen):
        if self.is_stopped:
            temp_surface = self.image.copy()
            temp_surface.fill(light_red, special_flags=pygame.BLEND_MULT)
            screen.blit(temp_surface, self.rect)
        else:
            screen.blit(self.image, self.rect)

class TrafficController:
    def __init__(self):
        self.current_phase = 0
        self.timer_update = pygame.USEREVENT + 1
        pygame.time.set_timer(self.timer_update, 1000)
        self.emergency_mode = False
        self.emergency_lane = None

    def activate_emergency(self, lane):
        self.emergency_mode = True
        self.emergency_lane = lane

    def deactivate_emergency(self):
        self.emergency_mode = False
        self.emergency_lane = None

    def update(self, lights):
        if self.emergency_mode:
            # Set all lights to red except the emergency lane
            for i, light in enumerate(lights):
                if i == self.emergency_lane:
                    light.set_state("green")
                else:
                    light.set_state("red")
        else:
            current_light = lights[self.current_phase]
            if current_light.countdown <= 0:
                self.current_phase = (self.current_phase + 1) % 4
                # The random timing will be set in the set_state method
                lights[self.current_phase].set_state("green")
            
            for i, light in enumerate(lights):
                if i == self.current_phase:
                    if light.state != "green":
                        light.set_state("green")
                else:
                    light.set_state("red")

    def update_timers(self, lights):
        if not self.emergency_mode:
            current_light = lights[self.current_phase]
            if current_light.state == "green":
                current_light.countdown = max(0, current_light.countdown - 1)

def create_emergency_vehicle():
    direction = random.choice(list(Direction))
    
    # Use emergency lanes for vehicle positioning
    if direction == Direction.DOWN:
        x = lanes['down_emergency']
        y = -emergency_vehicle_height
    elif direction == Direction.UP:
        x = lanes['up_emergency']
        y = screen_height + emergency_vehicle_height
    elif direction == Direction.RIGHT:
        x = -emergency_vehicle_width
        y = lanes['right_emergency']
    else:  # LEFT
        x = screen_width + emergency_vehicle_width
        y = lanes['left_emergency']
    
    return EmergencyVehicle(x, y, direction), direction_to_index(direction)

def direction_to_index(direction):
    return {
        Direction.DOWN: 0,
        Direction.UP: 1,
        Direction.LEFT: 2,
        Direction.RIGHT: 3
    }[direction]

def draw_emergency_lanes(screen):
    # Draw vertical emergency lanes
    pygame.draw.rect(screen, emergency_lane_color, 
                    (lanes['down_emergency'] - car_width//2, 0, car_width, screen_height))
    pygame.draw.rect(screen, emergency_lane_color, 
                    (lanes['up_emergency'] - car_width//2, 0, car_width, screen_height))
    
    # Draw horizontal emergency lanes
    pygame.draw.rect(screen, emergency_lane_color, 
                    (0, lanes['right_emergency'] - car_width//2, screen_width, car_width))
    pygame.draw.rect(screen, emergency_lane_color, 
                    (0, lanes['left_emergency'] - car_width//2, screen_width, car_width))

# Function to create a random number of cars for each lane
def create_random_cars():
    cars_group = pygame.sprite.Group()
    
    # Generate random number of cars for each direction (12-30 vehicles)
    down_count = random.randint(12, 30)
    up_count = random.randint(12, 30)
    right_count = random.randint(12, 30)
    left_count = random.randint(12, 30)
    
    print(f"Cars created - Down: {down_count}, Up: {up_count}, Right: {right_count}, Left: {left_count}")
    
    # Create cars for each direction with the random counts, distributing between lanes
    for i in range(down_count):
        # Alternate between lane 1 and lane 2 for better distribution
        lane_number = (i % 2) + 1
        lane_key = f'down_{lane_number}'
        cars_group.add(Car(lanes[lane_key], screen_height // 2 - 150 - i * car_gap, Direction.DOWN, lane_number))
    
    for i in range(up_count):
        lane_number = (i % 2) + 1
        lane_key = f'up_{lane_number}'
        cars_group.add(Car(lanes[lane_key], screen_height // 2 + 150 + i * car_gap, Direction.UP, lane_number))
    
    for i in range(right_count):
        lane_number = (i % 2) + 1
        lane_key = f'right_{lane_number}'
        cars_group.add(Car(screen_width // 2 - 150 - i * car_gap, lanes[lane_key], Direction.RIGHT, lane_number))
    
    for i in range(left_count):
        lane_number = (i % 2) + 1
        lane_key = f'left_{lane_number}'
        cars_group.add(Car(screen_width // 2 + 150 + i * car_gap, lanes[lane_key], Direction.LEFT, lane_number))
    
    return cars_group

# Initialize game objects
light_positions = [
    (screen_width // 2 - road_width//2 - 30, screen_height // 2 - road_width//2 - 30),
    (screen_width // 2 + road_width//2 + 30, screen_height // 2 + road_width//2 + 30),
    (screen_width // 2 - road_width//2 - 30, screen_height // 2 + road_width//2 + 30),
    (screen_width // 2 + road_width//2 + 30, screen_height // 2 - road_width//2 - 30)
]

# Initialize lights with correct initial countdown
light_orientations = ['down', 'up', 'left', 'right']
lights = [TrafficLight(pos, orient) for pos, orient in zip(light_positions, light_orientations)]
controller = TrafficController()

# Set initial state for the first light with random countdown
lights[0].set_state("green")

# Create cars with random counts
cars = create_random_cars()

font = pygame.font.Font(None, 36)

# Add legend for waiting vehicles count
legend_font = pygame.font.Font(None, 24)

# Emergency vehicle group
emergency_vehicles = pygame.sprite.Group()

# Timer event for regenerating cars
regenerate_cars_event = pygame.USEREVENT + 2
pygame.time.set_timer(regenerate_cars_event, 60000)  # Every 60 seconds

# Main game loop
clock = pygame.time.Clock()
running = True 

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == controller.timer_update:
            controller.update_timers(lights)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if emergency_button.collidepoint(event.pos):
                if not controller.emergency_mode:
                    emergency_vehicle, lane_index = create_emergency_vehicle()
                    emergency_vehicles.add(emergency_vehicle)
                    controller.activate_emergency(lane_index)
                else:
                    controller.deactivate_emergency()
                    emergency_vehicles.empty()
        elif event.type == regenerate_cars_event:
            # Regenerate cars with new random counts
            cars = create_random_cars()

    screen.fill(dark_green)

    # Draw main roads with increased width
    pygame.draw.rect(screen, grey, (screen_width // 2 - road_width//2, 0, road_width, screen_height))
    pygame.draw.rect(screen, grey, (0, screen_height // 2 - road_width//2, screen_width, road_width))

    # Draw emergency lanes
    draw_emergency_lanes(screen)

    # Draw lane dividers for vertical roads (dashed lines between lanes)
    for y in range(0, screen_height, 40):
        # Divider between down lanes
        pygame.draw.line(screen, white, 
                        (screen_width // 2 - 60, y), 
                        (screen_width // 2 - 60, y + 20), 3)
        
        # Divider between up lanes
        pygame.draw.line(screen, white, 
                        (screen_width // 2 + 60, y), 
                        (screen_width // 2 + 60, y + 20), 3)

    # Draw lane dividers for horizontal roads (dashed lines between lanes)
    for x in range(0, screen_width, 40):
        # Divider between right lanes
        pygame.draw.line(screen, white, 
                        (x, screen_height // 2 - 60), 
                        (x + 20, screen_height // 2 - 60), 3)
        
        # Divider between left lanes
        pygame.draw.line(screen, white, 
                        (x, screen_height // 2 + 60), 
                        (x + 20, screen_height // 2 + 60), 3)

    # Draw center dividers
    pygame.draw.line(screen, yellow, (screen_width // 2, 0), (screen_width // 2, screen_height), 5)
    pygame.draw.line(screen, yellow, (0, screen_height // 2), (screen_width, screen_height // 2), 5)

    # Draw emergency button
    button_color = red if controller.emergency_mode else green
    pygame.draw.rect(screen, button_color, emergency_button)
    button_text = "Cancel Emergency" if controller.emergency_mode else "Activate Emergency"
    text = font.render(button_text, True, white)
    text_rect = text.get_rect(center=emergency_button.center)
    screen.blit(text, text_rect)

    # Draw waiting vehicle legend
    legend_text = legend_font.render("Waiting vehicles count:", True, white)
    screen.blit(legend_text, (10, 60))

    # Draw direction labels
    directions = ["Downward", "Upward", "Leftward", "Rightward"]
    for i, direction in enumerate(directions):
        dir_text = legend_font.render(f"{direction}: {lights[i].stopped_cars}", True, white)
        screen.blit(dir_text, (10, 85 + i * 25))

    # Update traffic lights
    controller.update(lights)

    # Draw traffic lights
    for light in lights:
        light.draw()

    # Update and draw regular cars
    for car in cars:
        car.update(lights, cars)
        car.draw(screen)

    # Update and draw emergency vehicles
    for vehicle in emergency_vehicles:
        vehicle.update()
        vehicle.draw(screen)
        if not vehicle.active:
            emergency_vehicles.remove(vehicle)
            if len(emergency_vehicles) == 0:
                controller.deactivate_emergency()        
                     
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit() 