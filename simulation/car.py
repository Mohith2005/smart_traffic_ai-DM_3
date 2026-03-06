import pygame
import random

class Car:
    def __init__(self, lane, screen_width, screen_height):
        self.lane = lane
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        self.width = 20
        self.height = 40
        self.color = (random.randint(50, 200), random.randint(50, 200), random.randint(50, 200))
        self.speed = random.uniform(2.0, 4.0)
        self.is_stopped = False
        
        # Intersection stop lines (approximate for an 800x600 screen)
        # Center point is 400, 300
        self.stop_lines = {
            1: (screen_width // 2, 200),  # Top lane: going DOWN, stop before y=200
            2: (600, screen_height // 2), # Right lane: going LEFT, stop before x=600
            3: (200, screen_height // 2), # Left lane: going RIGHT, stop before x=200
            4: (screen_width // 2, 400)   # Bottom lane: going UP, stop before y=400
        }
        
        # Initial positions and movement vectors
        if self.lane == 1:
            self.x = screen_width // 2 - 30
            self.y = -50
            self.dx, self.dy = 0, 1
        elif self.lane == 2:
            self.x = screen_width + 50
            self.y = screen_height // 2 - 30
            self.dx, self.dy = -1, 0
            self.width, self.height = 40, 20
        elif self.lane == 3:
            self.x = -50
            self.y = screen_height // 2 + 10
            self.dx, self.dy = 1, 0
            self.width, self.height = 40, 20
        elif self.lane == 4:
            self.x = screen_width // 2 + 10
            self.y = screen_height + 50
            self.dx, self.dy = 0, -1

    def move(self, signal_state, other_cars=[]):
        """
        Move the car based on signal state and cars ahead.
        """
        # Determine if we need to stop for the light
        stop_for_light = False
        if signal_state == "RED":
            # Check if we are approaching the stop line and haven't passed it
            if self.lane == 1 and self.y < self.stop_lines[1][1]:
                if self.y + self.height >= self.stop_lines[1][1] - 5:
                    stop_for_light = True
            elif self.lane == 2 and self.x > self.stop_lines[2][0]:
                if self.x <= self.stop_lines[2][0] + 5:
                    stop_for_light = True
            elif self.lane == 3 and self.x < self.stop_lines[3][0]:
                if self.x + self.width >= self.stop_lines[3][0] - 5:
                    stop_for_light = True
            elif self.lane == 4 and self.y > self.stop_lines[4][1]:
                if self.y <= self.stop_lines[4][1] + 5:
                    stop_for_light = True

        # Check for cars ahead (very simple collision avoidance)
        stop_for_car = False
        for car in other_cars:
            if car != self and car.lane == self.lane:
                if self.lane == 1 and car.y > self.y and car.y - (self.y + self.height) < 15:
                    stop_for_car = True
                elif self.lane == 2 and car.x < self.x and self.x - (car.x + car.width) < 15:
                    stop_for_car = True
                elif self.lane == 3 and car.x > self.x and car.x - (self.x + self.width) < 15:
                    stop_for_car = True
                elif self.lane == 4 and car.y < self.y and self.y - (car.y + car.height) < 15:
                    stop_for_car = True

        # Adjust speed for YELLOW
        current_speed = self.speed
        if signal_state == "YELLOW":
            current_speed *= 0.5
            
        # Move if not stopped
        if not stop_for_light and not stop_for_car:
            self.x += self.dx * current_speed
            self.y += self.dy * current_speed
            self.is_stopped = False
        else:
            self.is_stopped = True

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, (int(self.x), int(self.y), self.width, self.height))
        
    def is_off_screen(self):
        if self.x < -100 or self.x > self.screen_width + 100 or \
           self.y < -100 or self.y > self.screen_height + 100:
            return True
        return False
