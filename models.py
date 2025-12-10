from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# --------------------------
# Cultivation Realm System
# --------------------------
class CultivationRealm(db.Model):
    __tablename__ = "cultivation_realm"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    order = db.Column(db.Integer, nullable=False)  # realm progression index
    stages = db.Column(db.Integer, default=9)      # stages per realm
    exp_per_stage = db.Column(db.Integer, default=100)
    hp_bonus = db.Column(db.Integer, default=50)
    qi_bonus = db.Column(db.Integer, default=40)
    reward_stones = db.Column(db.Integer, default=50)

class Player(db.Model):
    __tablename__ = "player"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)

    # Cultivation Progress
    cultivation_realm = db.Column(db.String(50), default="Body Refinement")  # textual realm
    cultivation_stage = db.Column(db.Integer, default=1)  # 1–9 inside realm
    exp = db.Column(db.Integer, default=0)  # per-stage exp

    # Core Stats
    level = db.Column(db.Integer, default=1)  # Character level (non-cultivation)
    spirit_stones = db.Column(db.Integer, default=0)

    hp = db.Column(db.Integer, default=100)
    max_hp = db.Column(db.Integer, default=100)
    qi = db.Column(db.Integer, default=50)
    max_qi = db.Column(db.Integer, default=50)

    # RPG Progression Stats
    str = db.Column(db.Integer, default=5)
    agi = db.Column(db.Integer, default=5)
    luk = db.Column(db.Integer, default=5)
    defn = db.Column(db.Integer, default=5)  # 'defense' but avoid SQL keyword

    # World progression
    current_city_id = db.Column(db.Integer, db.ForeignKey("city.id"), nullable=True)

    # Equipment placeholder (to be added later)
    equipped_weapon_id = db.Column(db.Integer, db.ForeignKey("item.id"), nullable=True)
    
    #Storage
    
    equipped_ring_id = db.Column(db.Integer, db.ForeignKey("storage_ring.id"))
    equipped_ring = db.relationship("StorageRing", foreign_keys=[equipped_ring_id], uselist=False)

    #Penalty
    hp_penalty = db.Column(db.Integer, default=0)
    qi_penalty = db.Column(db.Integer, default=0)
    atk_penalty = db.Column(db.Integer, default=0)
    def_penalty = db.Column(db.Integer, default=0)
    exp_penalty = db.Column(db.Integer, default=0)

    # Audit
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def gain_hp(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    def gain_qi(self, amount):
        self.qi = min(self.max_qi, self.qi + amount)


# --------------------------
# Exploration Realms (Dungeons / Adventure Zones)
# --------------------------
class ExplorationRealm(db.Model):
    __tablename__ = 'exploration_realm'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True)
    description = db.Column(db.Text)

    danger_level = db.Column(db.String(50))  # Low, Medium, High, Extreme
    entry_cost = db.Column(db.Integer)
    recommended_level = db.Column(db.Integer, default=1)

    reward_multiplier = db.Column(db.Float, default=1.0)
    exp_gained = db.Column(db.Integer, default=100)
    item_drop_chance = db.Column(db.Float, default=0.3)

    time_limit_minutes = db.Column(db.Integer, default=60)
    available = db.Column(db.Boolean, default=True)
    available_until = db.Column(db.DateTime)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'danger_level': self.danger_level,
            'entry_cost': self.entry_cost,
            'recommended_level': self.recommended_level,
            'reward_multiplier': self.reward_multiplier,
            'exp_gained': self.exp_gained,
            'item_drop_chance': self.item_drop_chance,
            'time_limit_minutes': self.time_limit_minutes,
            'available': self.available,
            'time_left': self.get_time_left()
        }

    def get_time_left(self):
        if self.available_until:
            remaining = self.available_until - datetime.utcnow()
            return max(0, int(remaining.total_seconds()))
        return None

    # Basic simulation for future gameplay
    def enter(self, character):
        if character.spirit_stones < self.entry_cost:
            return {'success': False, 'message': 'Not enough spirit stones'}

        character.spirit_stones -= self.entry_cost

        import random
        success_chance = random.random()
        base_success = 0.7 - (self.danger_level_multiplier() * 0.2)

        if success_chance < base_success:
            reward = int(self.entry_cost * self.reward_multiplier)
            character.spirit_stones += reward
            character.cultivation_exp += self.exp_gained
            return {
                'success': True,
                'message': f'Successfully explored {self.name}! Gained {reward} spirit stones.',
                'rewards': {'spirit_stones': reward, 'exp': self.exp_gained}
            }
        else:
            damage = int(character.hp * 0.2)
            character.hp = max(1, character.hp - damage)
            return {
                'success': False,
                'message': f'Failed to explore {self.name}! Took {damage} damage.',
                'damage_taken': damage
            }

    def danger_level_multiplier(self):
        multipliers = {
            'Low': 0.5,
            'Medium': 1.0,
            'High': 1.5,
            'Extreme': 2.0
        }
        return multipliers.get(self.danger_level, 1.0)

# --------------------------
# Items & Inventory System
# --------------------------

class Item(db.Model):
    __tablename__ = "item"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    # Item classes: Weapon, Pill, Material, Accessory
    category = db.Column(db.String(50), nullable=False, default="Material")

    # Crafting depth
    rarity = db.Column(db.String(50), default="Common")  # Common, Uncommon, Rare, Epic, Legendary
    value = db.Column(db.Integer, default=10)  # price in spirit stones

    # Stat buffs for equipment/pills
    hp_bonus = db.Column(db.Integer, default=0)
    qi_bonus = db.Column(db.Integer, default=0)
    str_bonus = db.Column(db.Integer, default=0)
    agi_bonus = db.Column(db.Integer, default=0)
    luk_bonus = db.Column(db.Integer, default=0)
    def_bonus = db.Column(db.Integer, default=0)

    description = db.Column(db.String(255))


class Inventory(db.Model):
    __tablename__ = "inventory"

    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey("player.id"))
    item_id = db.Column(db.Integer, db.ForeignKey("item.id"))

    quantity = db.Column(db.Integer, default=1)

    # 👇 NEW COLUMN: where the item is stored
    # "bag" or "ring"
    location = db.Column(db.String(20), default="bag")

    player = db.relationship("Player", backref="inventory", lazy=True)
    item = db.relationship("Item")

# --------------------------
# City / World System
# --------------------------

class City(db.Model):
    __tablename__ = "city"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(255))

    # unlock: min realm requirement?
    required_realm = db.Column(db.String(50), default="Body Refinement")

    # recommended level
    recommended_level = db.Column(db.Integer, default=1)

    # Travel cost (spirit stones)
    travel_cost = db.Column(db.Integer, default=10)

class StorageRing(db.Model):
    __tablename__ = "storage_ring"

    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("player.id"))
    name = db.Column(db.String(100), default="Basic Storage Ring")

    # If True → Unlimited capacity
    unlimited = db.Column(db.Boolean, default=False)

    # Optional size for limited rings
    capacity = db.Column(db.Integer, default=0)

    # Relationship
    owner = db.relationship("Player", foreign_keys=[owner_id], backref="rings")

# --------------------------
# Alchemy System
# --------------------------

class AlchemyRecipe(db.Model):
    __tablename__ = "alchemy_recipe"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    required_realm = db.Column(db.String(50), default="Body Refinement")
    result_item_id = db.Column(db.Integer, db.ForeignKey("item.id"))
    result_quantity = db.Column(db.Integer, default=1)

    # relationship to Ingredients — NO backref
    ingredients = db.relationship(
        "RecipeIngredient",
        foreign_keys="RecipeIngredient.recipe_id",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "required_realm": self.required_realm,
            "ingredients": [
                {
                    "item_name": ing.item.name,
                    "quantity_required": ing.quantity_required
                }
                for ing in self.ingredients
            ]
        }



class RecipeIngredient(db.Model):
    __tablename__ = "recipe_ingredient"

    id = db.Column(db.Integer, primary_key=True)
    recipe_id = db.Column(db.Integer, db.ForeignKey("alchemy_recipe.id"))
    item_id = db.Column(db.Integer, db.ForeignKey("item.id"))
    quantity_required = db.Column(db.Integer, default=1)

    # relationship to Item
    item = db.relationship("Item")

    # relationship to Recipe
    item = db.relationship("Item")
    recipe = db.relationship("AlchemyRecipe", foreign_keys=[recipe_id])


# --------------------------
# Market System
# --------------------------

class MarketItem(db.Model):
    __tablename__ = "market_item"

    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey("item.id"))
    price = db.Column(db.Integer, nullable=False)
    stock = db.Column(db.Integer, default=999999)

    item = db.relationship("Item")  # ensure this exists

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.item.name,  # <-- FIX
            "description": self.item.description or "",  # <-- FIX
            "price": self.price,
            "stock": self.stock
        }

class Disease(db.Model):
    __tablename__ = "disease"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    severity = db.Column(db.Integer, default=1)   # 1–10 scale

class PlayerDisease(db.Model):
    __tablename__ = "player_disease"

    id = db.Column(db.Integer, primary_key=True)
    player_id = db.Column(db.Integer, db.ForeignKey("player.id"))
    disease_id = db.Column(db.Integer, db.ForeignKey("disease.id"))
    active = db.Column(db.Boolean, default=True)

    disease = db.relationship("Disease")

class PillEffect(db.Model):
    __tablename__ = "pill_effect"

    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey("item.id"))

    effect_type = db.Column(db.String(50))  
    # restore_hp, restore_qi, detox, cure_disease, 
    # buff_stat, boost_breakthrough, temp_shield, etc.

    amount = db.Column(db.Integer, default=0)
    duration_seconds = db.Column(db.Integer, default=0)

    # For disease cure
    disease_id = db.Column(db.Integer, db.ForeignKey("disease.id"), nullable=True)

    disease = db.relationship("Disease")

class DiseaseEffect(db.Model):
    __tablename__ = "disease_effect"

    id = db.Column(db.Integer, primary_key=True)
    disease_id = db.Column(db.Integer, db.ForeignKey("disease.id"))
    effect_type = db.Column(db.String(50))
    amount = db.Column(db.Integer)

    disease = db.relationship("Disease", backref="effects")



