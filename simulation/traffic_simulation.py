import pygame
import math
import time
from simulation.traffic_light import TrafficLight
from simulation.car import Car

class TrafficSimulation:
    def __init__(self, width=900, height=650):
        pygame.init()
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Smart Traffic Intersection Simulation")

        self.clock = pygame.time.Clock()
        self.running = True

        # ── Colours ───────────────────────────────────────────────────────
        self.BG_COLOR         = (34, 139, 34)
        self.ROAD_COLOR       = (70, 70, 70)
        self.LINE_COLOR       = (255, 255, 255)
        self.YELLOW_LINE      = (255, 210, 0)
        self.PANEL_BG         = (20, 20, 30)
        self.PANEL_BORDER     = (80, 80, 120)
        self.EMERGENCY_RED    = (200, 0, 0)
        self.EMERGENCY_BRIGHT = (255, 60, 60)

        self.road_width = 160

        # ── Traffic lights ────────────────────────────────────────────────
        hw = self.width  // 2
        hh = self.height // 2
        rw = self.road_width // 2
        self.lights = {
            1: TrafficLight(hw - rw - 40,  hh - rw - 90, "vertical"),
            2: TrafficLight(hw + rw + 10,  hh - rw - 40, "horizontal"),
            3: TrafficLight(hw - rw - 90,  hh + rw + 10, "horizontal"),
            4: TrafficLight(hw + rw + 10,  hh + rw + 10, "vertical"),
        }

        self.cars  = []
        self.font  = pygame.font.SysFont("segoeui", 20)
        self.font_sm = pygame.font.SysFont("segoeui", 16)
        self.font_lg = pygame.font.SysFont("segoeui", 26, bold=True)

        self._alert_blink  = 0   # counter for blinking emergency banner

    # ── Spawning ──────────────────────────────────────────────────────────
    def spawn_car(self, lane):
        for c in self.cars:
            if c.lane == lane:
                if lane == 1 and c.y < 0:           return False
                if lane == 2 and c.x > self.width:  return False
                if lane == 3 and c.x < 0:           return False
                if lane == 4 and c.y > self.height: return False
        self.cars.append(Car(lane, self.width, self.height))
        return True

    # ── Road drawing ──────────────────────────────────────────────────────
    def draw_intersection(self):
        self.screen.fill(self.BG_COLOR)
        hw, hh, rw = self.width // 2, self.height // 2, self.road_width // 2

        # Road bodies
        pygame.draw.rect(self.screen, self.ROAD_COLOR,
                         (hw - rw, 0, self.road_width, self.height))
        pygame.draw.rect(self.screen, self.ROAD_COLOR,
                         (0, hh - rw, self.width, self.road_width))

        # Centre dividing lines (dashed-like, just draw them)
        pygame.draw.line(self.screen, self.YELLOW_LINE,
                         (hw, 0), (hw, hh - rw), 2)
        pygame.draw.line(self.screen, self.YELLOW_LINE,
                         (hw, hh + rw), (hw, self.height), 2)
        pygame.draw.line(self.screen, self.YELLOW_LINE,
                         (0, hh), (hw - rw, hh), 2)
        pygame.draw.line(self.screen, self.YELLOW_LINE,
                         (hw + rw, hh), (self.width, hh), 2)

        # Stop lines
        stop_thick = 4
        pygame.draw.line(self.screen, self.LINE_COLOR,
                         (hw - rw, hh - rw), (hw, hh - rw), stop_thick)  # Lane 1
        pygame.draw.line(self.screen, self.LINE_COLOR,
                         (hw + rw, hh - rw), (hw + rw, hh), stop_thick)  # Lane 2
        pygame.draw.line(self.screen, self.LINE_COLOR,
                         (hw - rw, hh + rw), (hw - rw, hh), stop_thick)  # Lane 3
        pygame.draw.line(self.screen, self.LINE_COLOR,
                         (hw, hh + rw), (hw + rw, hh + rw), stop_thick)  # Lane 4

        # Lane labels on road
        labels = {1: (hw - rw + 8, 8),  2: (hw + rw + 8, hh - rw + 8),
                  3: (8, hh + rw + 8),  4: (hw + 8, hh + rw + 8)}
        for ln, pos in labels.items():
            lbl = self.font_sm.render(f"Lane {ln}", True, (200, 200, 200))
            self.screen.blit(lbl, pos)

    # ── Dashboard panel ───────────────────────────────────────────────────
    def draw_dashboard(self, data):
        panel = pygame.Rect(self.width - 210, 10, 200, 300)
        pygame.draw.rect(self.screen, self.PANEL_BG, panel, border_radius=8)
        pygame.draw.rect(self.screen, self.PANEL_BORDER, panel, 2, border_radius=8)

        title = self.font.render("DASHBOARD", True, (255, 255, 255))
        self.screen.blit(title, (panel.x + 10, panel.y + 8))

        y = panel.y + 36
        fps_surf = self.font_sm.render(f"YOLO FPS: {data.get('fps', 0):.1f}",
                                       True, (180, 180, 255))
        self.screen.blit(fps_surf, (panel.x + 10, y));  y += 26

        # Emergency indicator
        em = data.get('emergency_active', False)
        em_lane = data.get('emergency_lane', None)
        em_color = (255, 80, 80) if em else (120, 120, 120)
        em_surf = self.font_sm.render(
            f"Emergency: {'LANE ' + str(em_lane) if em else 'None'}",
            True, em_color)
        self.screen.blit(em_surf, (panel.x + 10, y));  y += 26

        # Per-lane stats
        counts = data.get('lane_counts', {1: 0, 2: 0, 3: 0, 4: 0})
        states = data.get('signal_states',
                          {1: "RED", 2: "RED", 3: "RED", 4: "RED"})

        pygame.draw.line(self.screen, self.PANEL_BORDER,
                         (panel.x + 5, y), (panel.right - 5, y), 1); y += 6

        for k in range(1, 5):
            state_val = states.get(k, "RED")
            sig_col = {"GREEN": (0, 220, 0),
                       "YELLOW": (255, 220, 0),
                       "RED": (220, 50, 50)}.get(state_val, (220, 50, 50))

            lane_surf  = self.font_sm.render(
                f"L{k}: {counts.get(k, 0):>2} cars", True, (230, 230, 230))
            state_surf = self.font_sm.render(f"[{state_val}]", True, sig_col)

            self.screen.blit(lane_surf,  (panel.x + 10, y))
            self.screen.blit(state_surf, (panel.x + 115, y))
            y += 24

    # ── Emergency alert banner across the bottom ──────────────────────────
    def draw_emergency_alert(self, data):
        em = data.get('emergency_active', False)
        em_lane = data.get('emergency_lane', None)
        if not em:
            return

        self._alert_blink += 1
        # Blink every ~20 frames
        if (self._alert_blink // 20) % 2 == 0:
            color = self.EMERGENCY_RED
        else:
            color = self.EMERGENCY_BRIGHT

        bh = 50   # banner height
        banner = pygame.Surface((self.width, bh))
        banner.fill(color)
        self.screen.blit(banner, (0, self.height - bh))

        msg = f"🚨  EMERGENCY VEHICLE DETECTED – Lane {em_lane}  –  PRIORITY SIGNAL ACTIVATED  🚨"
        txt = self.font_lg.render(msg, True, (255, 255, 255))
        tx  = self.width // 2 - txt.get_width() // 2
        self.screen.blit(txt, (tx, self.height - bh + 10))

    # ── Main frame update ─────────────────────────────────────────────────
    def run_frame(self, shared_data):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

        states = shared_data.get('signal_states',
                                 {1: "RED", 2: "RED", 3: "RED", 4: "RED"})
        counts = shared_data.get('lane_counts', {1: 0, 2: 0, 3: 0, 4: 0})

        # Sync traffic lights
        for k, light in self.lights.items():
            light.set_state(states.get(k, "RED"))

        # Spawn cars proportional to live counts
        for lane, count in counts.items():
            in_lane = sum(1 for c in self.cars if c.lane == lane)
            if in_lane < count:
                self.spawn_car(lane)

        # Move cars
        for car in self.cars:
            car.move(states.get(car.lane, "RED"), self.cars)

        # Remove off-screen cars
        self.cars = [c for c in self.cars if not c.is_off_screen()]

        # ── Render ─────────────────────────────────────────────────────
        self.draw_intersection()
        for car in self.cars:
            car.draw(self.screen)
        for light in self.lights.values():
            light.draw(self.screen)
        self.draw_dashboard(shared_data)
        self.draw_emergency_alert(shared_data)   # blinking banner at bottom

        pygame.display.flip()
        self.clock.tick(60)

    def quit(self):
        pygame.quit()
