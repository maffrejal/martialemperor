import random

class CombatSystem:
    def __init__(self):
        self.critical_multiplier = 1.5
        self.dodge_chance_base = 0.05
    
    def fight(self, character, enemy):
        """Simulate a battle between character and enemy"""
        char_health = character.health
        enemy_health = enemy.health
        
        battle_log = []
        rounds = 0
        
        while char_health > 0 and enemy_health > 0 and rounds < 50:
            rounds += 1
            
            # Character attacks
            if random.random() > self.dodge_chance_base:
                damage = self.calculate_damage(character.attack_power, enemy.defense)
                enemy_health -= damage
                battle_log.append(f"Round {rounds}: You hit {enemy.name} for {damage} damage!")
            else:
                battle_log.append(f"Round {rounds}: {enemy.name} dodged your attack!")
            
            if enemy_health <= 0:
                break
            
            # Enemy attacks
            if random.random() > self.dodge_chance_base:
                damage = self.calculate_damage(enemy.attack_power, character.defense)
                char_health -= damage
                battle_log.append(f"Round {rounds}: {enemy.name} hit you for {damage} damage!")
            else:
                battle_log.append(f"Round {rounds}: You dodged {enemy.name}'s attack!")
        
        # Determine outcome
        if char_health > 0:
            outcome = 'Win'
            exp_gained = enemy.exp_reward
            stones_gained = enemy.spirit_stone_reward
            
            character.health = char_health
            character.cultivation_exp += exp_gained
            character.spirit_stones += stones_gained
            
            # Chance for item drop
            if random.random() < enemy.drop_chance:
                # Add item drop logic
                pass
            
            result = {
                'success': True,
                'outcome': outcome,
                'message': f'Defeated {enemy.name}!',
                'health_remaining': char_health,
                'exp_gained': exp_gained,
                'spirit_stones_gained': stones_gained,
                'battle_log': battle_log
            }
        else:
            outcome = 'Loss'
            # Penalty for losing
            character.health = 1
            character.spirit_stones = max(0, character.spirit_stones - 100)
            
            result = {
                'success': False,
                'outcome': outcome,
                'message': f'Defeated by {enemy.name}!',
                'battle_log': battle_log
            }
        
        # Log the battle
        battle_log_entry = BattleLog(
            character_id=character.id,
            enemy_id=enemy.id,
            outcome=outcome,
            damage_dealt=enemy.health - enemy_health,
            damage_taken=character.health - char_health,
            rounds=rounds,
            exp_gained=exp_gained if outcome == 'Win' else 0,
            spirit_stones_gained=stones_gained if outcome == 'Win' else 0
        )
        
        return result
    
    def calculate_damage(self, attack, defense, critical_chance=0.05):
        """Calculate damage with critical hits"""
        base_damage = max(1, attack - (defense * 0.3))
        
        if random.random() < critical_chance:
            base_damage *= self.critical_multiplier
            base_damage = int(base_damage)
        
        return int(base_damage)
    
    def use_skill(self, character, skill_name, target):
        """Use a specific skill in battle"""
        skills = {
            'iron_fist': {'damage_multiplier': 1.2, 'qi_cost': 10},
            'qi_blast': {'damage_multiplier': 2.0, 'qi_cost': 50},
            'defensive_stance': {'defense_multiplier': 1.5, 'qi_cost': 20},
            'healing_technique': {'heal_percent': 0.2, 'qi_cost': 30}
        }
        
        skill = skills.get(skill_name)
        if not skill:
            return {'success': False, 'message': 'Unknown skill'}
        
        if character.qi_energy < skill.get('qi_cost', 0):
            return {'success': False, 'message': 'Not enough Qi energy'}
        
        character.qi_energy -= skill.get('qi_cost', 0)
        
        if skill_name == 'healing_technique':
            heal_amount = int(character.max_health * skill['heal_percent'])
            character.health = min(character.max_health, character.health + heal_amount)
            return {'success': True, 'heal_amount': heal_amount}
        
        return {'success': True, 'damage_multiplier': skill.get('damage_multiplier', 1.0)}