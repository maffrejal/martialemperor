class EconomySystem:
    def __init__(self):
        pass
    
    def calculate_price(self, base_price, city_multiplier=1.0, discount=0.0):
        """Calculate final price with multipliers"""
        return int(base_price * city_multiplier * (1 - discount))
    
    def calculate_travel_cost(self, distance, character_level=1):
        """Calculate travel cost between cities"""
        base_cost = 100
        return int(base_cost * distance * (1 - (character_level * 0.01)))