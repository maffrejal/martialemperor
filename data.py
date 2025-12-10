from models import db, Realm
from datetime import datetime, timedelta

def initialize_data():
    # Check if realms already exist
    if Realm.query.count() == 0:
        realms = [
            Realm(
                name="Ancient Dragon Tomb",
                description="Ancient burial ground of celestial dragons",
                danger_level="EXTREME",
                reward_multiplier="75%",
                time_limit_minutes=155,
                death_risk=78,
                entry_cost=500,
                available=True,
                available_until=datetime.utcnow() + timedelta(hours=2, minutes=35)
            ),
            Realm(
                name="Ancient Ruins",
                description="Hidden treasure swell",
                danger_level="35%",
                reward_multiplier="42.5",
                time_limit_minutes=45,
                death_risk=25,
                entry_cost=200,
                available=True,
                available_until=datetime.utcnow() + timedelta(minutes=45)
            ),
            Realm(
                name="Demonic Abyss",
                description="Corrupted realm of darkness",
                danger_level="LEGENDARY",
                reward_multiplier="40.0",
                time_limit_minutes=72,
                death_risk=65,
                entry_cost=350,
                available=True,
                available_until=datetime.utcnow() + timedelta(hours=1, minutes=12)
            ),
            Realm(
                name="Celestial Garden",
                description="Heavenly herbs and medicines",
                danger_level="15%",
                reward_multiplier="x1.8",
                time_limit_minutes=185,
                death_risk=10,
                entry_cost=150,
                available=True,
                available_until=datetime.utcnow() + timedelta(hours=3, minutes=5)
            ),
            Realm(
                name="Forbidden Zone",
                description="Unknown dangers but immense rewards",
                danger_level="777",
                reward_multiplier="x12.0",
                time_limit_minutes=28,
                death_risk=90,
                entry_cost=1000,
                available=True,
                available_until=datetime.utcnow() + timedelta(minutes=28)
            )
        ]
        
        for realm in realms:
            db.session.add(realm)
        
        db.session.commit()
        print("Initial data created!")