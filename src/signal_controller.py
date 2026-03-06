import time
from enum import Enum

class SignalState(Enum):
    RED = "RED"
    GREEN = "GREEN"
    YELLOW = "YELLOW"

class SignalController:
    def __init__(self, base_time=5.0, time_per_vehicle=1.0, yellow_time=2.0):
        self.base_time = base_time
        self.time_per_vehicle = time_per_vehicle
        self.yellow_time = yellow_time
        
        # Initial states (Lane 1 starts GREEN, others RED)
        self.states = {
            1: SignalState.GREEN,
            2: SignalState.RED,
            3: SignalState.RED,
            4: SignalState.RED
        }
        
        self.current_green_lane = 1
        self.timer = 0.0
        self.last_update_time = time.time()
        
        # Calculate initial green time for lane 1
        self.current_phase_duration = self.base_time
        
        self.emergency_mode = False
        self.saved_states = None
        self.saved_green_lane = None
        self.saved_timer = None
        self.saved_phase_duration = None

    def update(self, lane_counts, emergency_status):
        """
        Update signal states based on time elapsed, lane counts, and emergency status.
        `emergency_status` is a dict {lane_id: bool}.
        """
        current_time = time.time()
        dt = current_time - self.last_update_time
        self.last_update_time = current_time
        
        # Check for emergency
        emergency_lane = None
        for lane, is_emergency in emergency_status.items():
            if is_emergency:
                emergency_lane = lane
                break
                
        if emergency_lane is not None:
            if not self.emergency_mode:
                # Enter emergency mode, save current state
                self.emergency_mode = True
                self.saved_states = self.states.copy()
                self.saved_green_lane = self.current_green_lane
                self.saved_timer = self.timer
                self.saved_phase_duration = self.current_phase_duration
            
            # Immediately switch emergency lane to GREEN, others to RED
            for lane in self.states:
                if lane == emergency_lane:
                    self.states[lane] = SignalState.GREEN
                else:
                    self.states[lane] = SignalState.RED
            # Don't increment timer while in emergency mode
            return self.states

        elif self.emergency_mode:
            # Emergency cleared, restore previous state
            self.emergency_mode = False
            self.states = self.saved_states
            self.current_green_lane = self.saved_green_lane
            self.timer = self.saved_timer
            self.current_phase_duration = self.saved_phase_duration
            # Recalculate duration just in case counts changed drastically? Optional.
            pass

        # Normal operation
        self.timer += dt
        
        if self.states[self.current_green_lane] == SignalState.GREEN:
            if self.timer >= self.current_phase_duration:
                # Switch to yellow
                self.states[self.current_green_lane] = SignalState.YELLOW
                self.timer = 0.0
                self.current_phase_duration = self.yellow_time
                
        elif self.states[self.current_green_lane] == SignalState.YELLOW:
            if self.timer >= self.current_phase_duration:
                # Switch to red
                self.states[self.current_green_lane] = SignalState.RED
                
                # Switch next lane to green
                self.current_green_lane = (self.current_green_lane % 4) + 1
                self.states[self.current_green_lane] = SignalState.GREEN
                
                self.timer = 0.0
                # Calculate new green duration based on counts
                # If the system isn't constantly updating counts, we can just use the latest we have.
                count = lane_counts.get(self.current_green_lane, 0)
                self.current_phase_duration = self.base_time + (count * self.time_per_vehicle)

        return self.states
        
    def get_states(self):
        return {k: v.value for k, v in self.states.items()}
