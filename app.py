from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime, timedelta
import random
import os
#from models import db, Character, City, Item, StorageRing, House, AlchemyRecipe, Realm, BattleLog, MarketItem
from models import (
    db,
    Player,
    CultivationRealm,
    ExplorationRealm,
    Item,
    Inventory,
    StorageRing,
    MarketItem,      # 👈 ADD THIS
    AlchemyRecipe,       # 👈 ADD
    RecipeIngredient,
    Disease,
    PlayerDisease,
    PillEffect,

)
from game_logic.combat import CombatSystem
from game_logic.cultivation import CultivationSystem
from game_logic.economy import EconomySystem

app = Flask(__name__)
#app.config.from_pyfile('config.py')
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:abc123@localhost:5432/martial_emperor'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.secret_key = "s3cr3t_x1anxi4_ultimate_power" 

db.init_app(app)
with app.app_context():
    db.create_all()
    
migrate = Migrate(app, db)
combat_system = CombatSystem()
cultivation_system = CultivationSystem()
economy_system = EconomySystem()

from models import Player
from models import Inventory #, Resource
from models import CultivationRealm as Realm

# Initialize database
#@app.before_first_request
#def initialize_database():
#    db.create_all()
#    from data.seed_data import initialize_all_data
#    initialize_all_data()

# Helper function to get current character
def get_current_character():
    if 'character_id' in session:
        return Character.query.get(session['character_id'])
    return None
def AddItem(player_id, item_id, qty):
    inv = Inventory.query.filter_by(player_id=player_id, item_id=item_id).first()
    if inv:
        inv.quantity += qty
    else:
        inv = Inventory(player_id=player_id, item_id=item_id, quantity=qty)
        db.session.add(inv)


def ConsumeItem(player_id, item_id, qty):
    inv = Inventory.query.filter_by(player_id=player_id, item_id=item_id).first()
    if inv:
        inv.quantity -= qty
        if inv.quantity <= 0:
            db.session.delete(inv)

def get_total_item_count(player_id, item_id):
    """Returns total count from bag + storage ring."""
    total = db.session.query(db.func.sum(Inventory.quantity)) \
        .filter_by(player_id=player_id, item_id=item_id) \
        .scalar()
    return total or 0           

def AddItem(player_id, item_id, qty, location="bag"):
    inv = Inventory.query.filter_by(player_id=player_id, item_id=item_id, location=location).first()
    if inv:
        inv.quantity += qty
    else:
        inv = Inventory(player_id=player_id, item_id=item_id, quantity=qty, location=location)
        db.session.add(inv)

def bag_capacity(player):
    capacity_map = {
        "Body Refinement": 10,
        "Qi Gathering": 20,
        "Foundation Establishment": 40,
        "Core Formation": 70,
        "Nascent Soul": 110
    }
    # Default if unknown realm:
    return capacity_map.get(player.cultivation_realm, 10)

def apply_stat_buff(player, effect):
    # Example: +10 STR for 180 seconds
    # Store temporary buffs in player attributes
    player.temp_buff_stat = effect.amount
    player.temp_buff_expires = datetime.utcnow() + timedelta(seconds=effect.duration_seconds)

def attempt_realm_advance(player):
    # VERY basic temporary version
    stages = ["Body Refinement", "Qi Gathering", "Foundation Establishment",
              "Core Formation", "Nascent Soul"]

    idx = stages.index(player.cultivation_realm)
    if idx + 1 < len(stages):
        player.cultivation_realm = stages[idx + 1]
        return f"You advanced to {player.cultivation_realm}!"
    return "You cannot advance further."



@app.route("/")
def index():
    player = Player.query.first()
    if player:
        return redirect(url_for("dashboard"))
    return redirect(url_for("new_game"))


@app.route("/dashboard")
def dashboard():
    player = Player.query.first()
    diseases = PlayerDisease.query.filter_by(player_id=player.id, active=True).all()

    # Reset penalties
    player.hp_penalty = 0
    player.qi_penalty = 0
    player.atk_penalty = 0
    player.def_penalty = 0
    player.exp_penalty = 0

    # Apply DB-based disease effects
    for pd in diseases:
        for eff in pd.disease.effects:
            field = eff.effect_type
            setattr(player, field, getattr(player, field) + eff.amount)

    db.session.commit()

    # Compute final effective stats
    effective_hp = max(0, player.hp - player.hp_penalty)
    effective_qi = max(0, player.qi - player.qi_penalty)
    effective_atk = max(0, player.str - player.atk_penalty)
    effective_def = max(0, player.defn - player.def_penalty)

    # Load inventory
    inventory = Inventory.query.filter_by(player_id=player.id).all()

    return render_template(
        "dashboard.html",
        player=player,
        inventory=inventory,
        diseases=diseases,
        effective_hp=effective_hp,
        effective_qi=effective_qi,
        effective_atk=effective_atk,
        effective_def=effective_def
    )

@app.route("/cultivate", methods=["POST"])
def cultivate():
    player = Player.query.first()

    realm = CultivationRealm.query.filter_by(name=player.cultivation_realm).first()
    if not realm:
        realm = CultivationRealm.query.filter_by(order=1).first()
        player.cultivation_realm = realm.name

    # Increase stats slightly on cultivation
    player.hp = min(player.max_hp, player.hp + 50)
    player.qi = min(player.max_qi, player.qi + 50)

    # EXP gain
    player.exp += 10

    # Stage breakthrough
    if player.exp >= realm.exp_per_stage:
        player.exp = 0
        player.cultivation_stage += 1
        player.spirit_stones += realm.reward_stones

        # Increase max stats per stage
        player.max_hp += realm.hp_bonus
        player.max_qi += realm.qi_bonus

        # Full realm breakthrough
        if player.cultivation_stage > realm.stages:
            next_realm = CultivationRealm.query.filter_by(order=realm.order + 1).first()
            if next_realm:
                player.cultivation_realm = next_realm.name
                player.cultivation_stage = 1
                flash(f"🌟 Breakthrough! You advanced to {player.cultivation_realm} Realm!")
            else:
                flash("🔥 You attained the peak of cultivation!")
                player.cultivation_stage = realm.stages

    db.session.commit()

    return jsonify({
        "hp": player.hp,
        "max_hp": player.max_hp,
        "qi": player.qi,
        "max_qi": player.max_qi,
        "exp": player.exp,
        "stage": player.cultivation_stage,
        "stones": player.spirit_stones,
        "realm": player.cultivation_realm
    })



@app.route('/new_game', methods=['GET'])
def new_game():
    if request.method == 'POST':
        character = Character(
            name=request.form.get('name', 'Cultivator'),
            current_city_id=1,  # Start at Jade Lotus City
            house_id=1
        )
        db.session.add(character)
        db.session.commit()
        session['character_id'] = character.id
        return redirect(url_for('index'))
    
    return render_template('new_game.html')
    
@app.route('/world')
def world():
    character = get_current_character()
    cities = City.query.all()
    current_city = City.query.get(character.current_city_id) if character else None
    
    return render_template('world.html', 
                         character=character, 
                         cities=cities,
                         current_city=current_city)

# @app.route('/market')
# def market():
    # character = get_current_character()
    # current_city = City.query.get(character.current_city_id) if character else None
    # market_items = MarketItem.query.filter_by(city_id=character.current_city_id).all()
    
    # return render_template('market.html', 
                         # character=character,
                         # market_items=market_items,
                         # current_city=current_city)

@app.route('/house')
def house():
    character = get_current_character()
    house = House.query.get(character.house_id) if character else None
    upgrades = Item.query.filter_by(type='house_upgrade').all()
    
    return render_template('house.html', 
                         character=character,
                         house=house,
                         upgrades=upgrades)

# @app.route('/storage')
# def storage():
    # character = get_current_character()
    # storage_rings = StorageRing.query.filter_by(character_id=character.id).all() if character else []
    # items = character.get_inventory() if character else []
    
    # return render_template('storage.html',
                         # character=character,
                         # storage_rings=storage_rings,
                         # items=items)

@app.route('/alchemy_view')
def alchemy_view():
    character = get_current_character()
    recipes = AlchemyRecipe.query.all()
    ingredients = Item.query.filter_by(type='herb').all()
    
    return render_template('alchemy.html',
                         character=character,
                         recipes=recipes,
                         ingredients=ingredients)

@app.route('/realms')
def realms():
    character = get_current_character()
    realms_list = Realm.query.filter_by(available=True).all()
    
    return render_template('realms.html',
                         character=character,
                         realms=realms_list)

@app.route('/battle')
def battle():
    character = get_current_character()
    enemies = Enemy.query.filter_by(difficulty='Medium').all()
    
    return render_template('battle.html',
                         character=character,
                         enemies=enemies)

# API Endpoints
@app.route('/api/travel/<int:city_id>', methods=['POST'])
def travel_to_city(city_id):
    character = get_current_character()
    city = City.query.get(city_id)
    
    if not character or not city:
        return jsonify({'success': False, 'message': 'Invalid request'})
    
    travel_cost = city.travel_cost
    if character.spirit_stones < travel_cost:
        return jsonify({'success': False, 'message': 'Not enough spirit stones'})
    
    character.spirit_stones -= travel_cost
    character.current_city_id = city_id
    character.stamina = max(0, character.stamina - 50)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'Traveled to {city.name}',
        'character': character.to_dict(),
        'city': city.to_dict()
    })

# @app.route('/api/buy_item/<int:item_id>', methods=['POST'])
# def buy_item(item_id):
    # character = get_current_character()
    # market_item = MarketItem.query.get(item_id)
    
    # if not character or not market_item:
        # return jsonify({'success': False, 'message': 'Item not found'})
    
    # if character.spirit_stones < market_item.price:
        # return jsonify({'success': False, 'message': 'Not enough spirit stones'})
    
    # # Check inventory space
    # if not character.has_inventory_space():
        # return jsonify({'success': False, 'message': 'Not enough inventory space'})
    
    # # Process purchase
    # character.spirit_stones -= market_item.price
    # character.add_item(market_item.item_id, 1)
    # db.session.commit()
    
    # return jsonify({
        # 'success': True,
        # 'message': f'Purchased {market_item.item.name}',
        # 'character': character.to_dict()
    # })


@app.route('/api/upgrade_house/<int:upgrade_id>', methods=['POST'])
def upgrade_house(upgrade_id):
    character = get_current_character()
    upgrade = Item.query.get(upgrade_id)
    
    if not character or not upgrade or upgrade.type != 'house_upgrade':
        return jsonify({'success': False, 'message': 'Invalid upgrade'})
    
    if character.spirit_stones < upgrade.price:
        return jsonify({'success': False, 'message': 'Not enough spirit stones'})
    
    character.house.upgrade(upgrade)
    character.spirit_stones -= upgrade.price
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'Upgraded house with {upgrade.name}',
        'house': character.house.to_dict()
    })

@app.route("/alchemy/craft/<int:recipe_id>", methods=["POST"])
def craft_item(recipe_id):
    player = Player.query.first()
    recipe = AlchemyRecipe.query.get_or_404(recipe_id)

    allowed_realms = ["Body Refinement", "Qi Gathering", "Foundation Establishment",
                      "Core Formation", "Nascent Soul"]

    player_realm = player.cultivation_realm or "Body Refinement"
    required_realm = recipe.required_realm or "Body Refinement"

    # Realm lock
    if allowed_realms.index(player_realm) < allowed_realms.index(required_realm):
        return jsonify({"error": "Realm too low to craft this!"}), 403

    # Check materials (bag + ring)
    for ing in recipe.ingredients:
        total = get_total_item_count(player.id, ing.item_id)
        if total < ing.quantity_required:
            return jsonify({"error": "Missing required ingredients!"}), 400

    # Consume mats first
    for ing in recipe.ingredients:
        ConsumeItem(player.id, ing.item_id, ing.quantity_required)

    # Add crafted output
    AddItem(player.id, recipe.result_item_id, recipe.result_quantity)

    db.session.commit()
    return jsonify({"success": True, "item": recipe.result_item.name})



@app.route('/api/enter_realm/<int:realm_id>', methods=['POST'])
def enter_realm(realm_id):
    character = get_current_character()
    realm = Realm.query.get(realm_id)
    
    if not character or not realm:
        return jsonify({'success': False, 'message': 'Realm not found'})
    
    if character.spirit_stones < realm.entry_cost:
        return jsonify({'success': False, 'message': 'Not enough spirit stones'})
    
    result = realm.enter(character)
    db.session.commit()
    
    return jsonify(result)

@app.route('/api/battle/attack/<int:enemy_id>', methods=['POST'])
def attack_enemy(enemy_id):
    character = get_current_character()
    enemy = Enemy.query.get(enemy_id)
    
    if not character or not enemy:
        return jsonify({'success': False, 'message': 'Invalid battle'})
    
    battle_result = combat_system.fight(character, enemy)
    db.session.commit()
    
    return jsonify(battle_result)

@app.route('/api/rest', methods=['POST'])
def rest():
    character = get_current_character()
    if not character:
        return jsonify({'success': False, 'message': 'Character not found'})
    
    # Restore stats based on house level
    house_bonus = character.house.rest_bonus if character.house else 1.0
    
    character.health = min(character.max_health, 
                          character.health + int(character.max_health * 0.3 * house_bonus))
    character.qi_energy = min(character.max_qi_energy,
                             character.qi_energy + int(character.max_qi_energy * 0.4 * house_bonus))
    character.stamina = character.max_stamina
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': f'Rested and recovered at your house (Bonus: {house_bonus}x)',
        'character': character.to_dict()
    })

@app.route("/start_game", methods=["POST"])
def start_game():
    player_name = request.form.get("player_name")

    # TODO: create a new player record in DB
    print("New Player:", player_name)

    # For now, just go to a placeholder page
    return redirect(url_for("index"))

@app.route("/alchemy", methods=["GET"])
def alchemy_api():
    try:
        recipes = AlchemyRecipe.query.all()
        data = [r.to_dict() for r in recipes]
        return jsonify(data)  # <-- must return JSON array
    except Exception as e:
        print("Alchemy API Error:", e)
        return jsonify({"error": str(e)}), 500


@app.route("/market", methods=["GET"])
def market_api():
    try:
        items = MarketItem.query.all()
        data = [i.to_dict() for i in items]
        return jsonify(data)
    except Exception as e:
        print("Market API Error:", e)
        return jsonify({"error": str(e)}), 500


@app.route("/market/buy/<int:market_id>", methods=["POST"])
def buy_item(market_id):
    player = Player.query.first()
    mi = MarketItem.query.get_or_404(market_id)

    # Stock check
    if mi.stock == 0:
        return jsonify({"error": "Out of stock!"}), 400

    # Afford check
    if player.spirit_stones < mi.price:
        return jsonify({"error": "Not enough spirit stones!"}), 400

    player.spirit_stones -= mi.price

    # Ring special handling
    if mi.item.category == "Accessory":  
        if not player.equipped_ring:
            # Auto-equip if no ring equipped
            ring = StorageRing(owner_id=player.id,
                               name=mi.item.name,
                               unlimited=(mi.item.rarity == "Epic"))
            db.session.add(ring)
            db.session.commit()
            player.equipped_ring_id = ring.id
        else:
            # Extra rings go into ring storage
            AddItem(player.id, mi.item.id, 1, location="ring")
    else:
        # Normal item -> bag or ring if bag full
        bag_slots = Inventory.query.filter_by(player_id=player.id, location="bag").with_entities(db.func.count()).scalar()
        if bag_slots >= bag_capacity(player):
            # if unlimited ring equipped → store inside
            if player.equipped_ring and player.equipped_ring.unlimited:
                AddItem(player.id, mi.item.id, 1, location="ring")
            else:
                return jsonify({"error": "Bag is full!"}), 400
        else:
            AddItem(player.id, mi.item.id, 1, location="bag")

    # Reduce stock (unless infinite)
    if mi.stock > 0:
        mi.stock -= 1

    db.session.commit()
    return jsonify({"success": True})

@app.route("/storage", methods=["GET"])
def storage():
    player = Player.query.first()

    bag_capacity_value = bag_capacity(player)

    # Bag items
    bag_items = Inventory.query.filter_by(player_id=player.id, location="bag").all()

    # Ring items
    ring_items = Inventory.query.filter_by(player_id=player.id, location="ring").all()

    return jsonify({
        "bag_capacity": bag_capacity_value,
        "bag_used": len(bag_items),
        "bag_items": [
            {"item": i.item.name, "qty": i.quantity}
            for i in bag_items
        ],
        "ring_items": [
            {"item": i.item.name, "qty": i.quantity}
            for i in ring_items
        ],
        "ring_name": player.equipped_ring.name if player.equipped_ring else None,
        "has_ring": bool(player.equipped_ring)
    })

@app.route("/inventory/action/<int:item_id>")
def inventory_action(item_id):
    effect = PillEffect.query.filter_by(item_id=item_id).first()

    if not effect:
        return jsonify({"type": "none"})

    return jsonify({
        "type": effect.effect_type,
        "amount": effect.amount,
        "duration": effect.duration_seconds,
        "disease": effect.disease.name if effect.disease else None,
        "disease_id": effect.disease_id
    })

@app.route("/inventory/use/<int:item_id>", methods=["POST"])
def use_pill(item_id):
    player = Player.query.first()

    inv = Inventory.query.filter_by(
        player_id=player.id,
        item_id=item_id,
        location="bag"
    ).first()

    if not inv or inv.quantity <= 0:
        return jsonify({"message": "No such pill!"}), 400

    effect = PillEffect.query.filter_by(item_id=item_id).first()

    if not effect:
        return jsonify({"message": "Nothing happens."})

    msg = ''

    # Apply different effects
    if effect.effect_type == "restore_hp":
        player.hp = min(player.max_hp, player.hp + effect.amount)
        msg = f"Recovered {effect.amount} HP."

    elif effect.effect_type == "restore_qi":
        player.qi = min(player.max_qi, player.qi + effect.amount)
        msg = f"Recovered {effect.amount} Qi."

    elif effect.effect_type == "restore_both":
        player.hp = min(player.max_hp, player.hp + effect.amount)
        player.qi = min(player.max_qi, player.qi + effect.amount)
        msg = f"Recovered {effect.amount} HP & Qi."

    elif effect.effect_type == "detox":
        # Remove all poison/dark effects
        PlayerDisease.query.filter_by(player_id=player.id).delete()
        msg = "Body cleansed of poison!"

    elif effect.effect_type == "cure_disease":
        disease = PlayerDisease.query.filter_by(
            player_id=player.id, disease_id=effect.disease_id
        ).first()

        if disease:
            disease.active = False
            msg = f"Cured: {effect.disease.name}"
        else:
            msg = "No such disease to cure."

    elif effect.effect_type == "buff_stat":
        apply_stat_buff(player, effect)
        msg = f"Temporarily increased stats by {effect.amount} for {effect.duration_seconds}s."

    elif effect.effect_type == "breakthrough":
        player.breakthrough_bonus += effect.amount
        msg = f"Breakthrough chance increased by {effect.amount}%!"

    elif effect.effect_type == "advance_realm":
        msg = attempt_realm_advance(player)

    # Consume one pill
    inv.quantity -= 1
    if inv.quantity <= 0:
        db.session.delete(inv)

    db.session.commit()

    return jsonify({"message": msg})

@app.route("/inventory/move/<int:item_id>", methods=["POST"])
def move_item(item_id):
    player = Player.query.first()

    # Must have ring equipped
    if not player.equipped_ring_id:
        return jsonify({"message": "No storage ring equipped!"}), 400

    ring_id = player.equipped_ring_id

    # Item in bag
    bag_item = Inventory.query.filter_by(
        player_id=player.id,
        item_id=item_id,
        location="bag"
    ).first()

    if not bag_item:
        return jsonify({"message": "Item not in bag!"}), 400

    # Move logic
    ring_item = Inventory.query.filter_by(
        player_id=player.id,
        item_id=item_id,
        location="ring"
    ).first()

    if ring_item:
        ring_item.quantity += bag_item.quantity
        db.session.delete(bag_item)
    else:
        bag_item.location = "ring"

    db.session.commit()

    return jsonify({"message": "Item moved to storage ring."})







if __name__ == '__main__':
    app.run(debug=True, port=5000)