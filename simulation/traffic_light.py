import pygame
from src.signal_controller import SignalState

class TrafficLight:
    def __init__(self, x, y, orientation="vertical"):
        self.x = x
        self.y = y
        self.orientation = orientation
        self.state = SignalState.RED
        self.radius = 10
        self.spacing = 25
        
        if orientation == "vertical":
            self.width = 30
            self.height = 80
        else:
            self.width = 80
            self.height = 30

    def set_state(self, state_str):
        if state_str == "GREEN":
            self.state = SignalState.GREEN
        elif state_str == "YELLOW":
            self.state = SignalState.YELLOW
        else:
            self.state = SignalState.RED

    def draw(self, surface):
        # Draw box
        pygame.draw.rect(surface, (50, 50, 50), (self.x, self.y, self.width, self.height), border_radius=5)
        
        # Define colors based on state
        red_color = (255, 0, 0) if self.state == SignalState.RED else (100, 0, 0)
        yellow_color = (255, 255, 0) if self.state == SignalState.YELLOW else (100, 100, 0)
        green_color = (0, 255, 0) if self.state == SignalState.GREEN else (0, 100, 0)
        
        if self.orientation == "vertical":
            cx = self.x + self.width // 2
            pygame.draw.circle(surface, red_color, (cx, self.y + 15), self.radius)
            pygame.draw.circle(surface, yellow_color, (cx, self.y + 15 + self.spacing), self.radius)
            pygame.draw.circle(surface, green_color, (cx, self.y + 15 + 2 * self.spacing), self.radius)
        else:
            cy = self.y + self.height // 2
            pygame.draw.circle(surface, red_color, (self.x + 15, cy), self.radius)
            pygame.draw.circle(surface, yellow_color, (self.x + 15 + self.spacing, cy), self.radius)
            pygame.draw.circle(surface, green_color, (self.x + 15 + 2 * self.spacing, cy), self.radius)
