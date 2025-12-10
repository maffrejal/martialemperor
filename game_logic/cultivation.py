import random
from datetime import datetime

class CultivationSystem:
    def __init__(self):
        self.stage_requirements = {
            1: 100, 2: 300, 3: 700, 4: 1500, 5: 3000,
            6: 6000, 7: 12000, 8: 25000, 9: 50000
        }
        self.breakthrough_chance = 0.3
    
    def cultivate(self, character):
        """Perform cultivation session"""
        if character.stamina < 50:
            return {'success': False, 'message': 'Not enough stamina'}
        
        # Calculate cultivation gains
        base_gain = 100
        house_bonus = character.house.cultivation_bonus if character.house else 1.0
        total_gain = int(base_gain * house_bonus)
        
        # Deduct stamina
        character.stamina = max(0, character.stamina - 50)
        character.cultivation_exp += total_gain
        
        # Check for breakthrough
        current_stage = character.body_refinement_stage
        next_stage_requirement = self.stage_requirements.get(current_stage + 1)
        
        breakthrough = False
        if next_stage_requirement and character.cultivation_exp >= next_stage_requirement:
            if random.random() < self.breakthrough_chance:
                character.body_refinement_stage += 1
                character.max_health += 200
                character.max_qi_energy += 100
                character.attack_power += 30
                character.defense += 20
                character.health = character.max_health
                character.qi_energy = character.max_qi_energy
                breakthrough = True
        
        character.last_cultivation = datetime.utcnow()
        
        return {
            'success': True,
            'exp_gained': total_gain,
            'breakthrough': breakthrough,
            'new_stage': character.body_refinement_stage if breakthrough else None,
            'message': f'Gained {total_gain} cultivation experience.' + 
                      (' Breakthrough achieved!' if breakthrough else '')
        }
    
    def can_breakthrough(self, character):
        """Check if character can attempt breakthrough"""
        current_stage = character.body_refinement_stage
        if current_stage >= 9:
            return False
        
        required_exp = self.stage_requirements.get(current_stage + 1, 0)
        return character.cultivation_exp >= required_exp
    
    def attempt_breakthrough(self, character, use_pill=False):
        """Attempt breakthrough to next stage with optional pill"""
        if not self.can_breakthrough(character):
            return {'success': False, 'message': 'Cannot breakthrough yet'}
        
        base_chance = self.breakthrough_chance
        if use_pill:
            base_chance += 0.3  # Pill adds 30% chance
        
        if random.random() < base_chance:
            # Success
            character.body_refinement_stage += 1
            character.max_health += 200
            character.max_qi_energy += 100
            character.attack_power += 30
            character.defense += 20
            character.health = character.max_health
            character.qi_energy = character.max_qi_energy
            
            return {
                'success': True,
                'message': f'Successfully broke through to Stage {character.body_refinement_stage}!',
                'new_stage': character.body_refinement_stage
            }
        else:
            # Failure
            damage = int(character.health * 0.1)
            character.health = max(1, character.health - damage)
            
            return {
                'success': False,
                'message': f'Breakthrough failed! Took {damage} damage.',
                'damage_taken': damage
            }