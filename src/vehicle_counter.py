class VehicleCounter:
    def __init__(self):
        # We maintain vehicle per lane for the current frame
        self.counts = {1: 0, 2: 0, 3: 0, 4: 0}
        self.emergency_vehicles = {1: False, 2: False, 3: False, 4: False}
        self.emergency_active = False
        
    def reset(self):
        """Reset counts for the new frame."""
        for lane in self.counts:
            self.counts[lane] = 0
            self.emergency_vehicles[lane] = False
        self.emergency_active = False
            
    def count_vehicle(self, lane, is_emergency):
        """Increment count for a given lane. Flag emergency if needed."""
        self.counts[lane] += 1
        if is_emergency:
            self.emergency_vehicles[lane] = True
            self.emergency_active = True
            
    def get_counts(self):
        return self.counts
        
    def get_emergency_status(self):
        return self.emergency_vehicles, self.emergency_active
