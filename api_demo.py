"""
Demonstration of the improved JsonDB API with automatic discovery.
"""

from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime
from enum import Enum
from src.jsondb import JsonDB


class Status(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"


@dataclass
class User:
    id: int
    name: str
    email: str
    status: Status
    tags: List[str]
    created_at: datetime
    last_login: Optional[datetime] = None


def main():
    print("🚀 JsonDB with Automatic Discovery Demo")
    print("=" * 45)
    
    # Create some sample data
    users = [
        User(
            id=1,
            name="Alice Johnson", 
            email="alice@example.com",
            status=Status.ACTIVE,
            tags=["admin", "python"],
            created_at=datetime(2023, 1, 15, 10, 0, 0),
            last_login=datetime(2023, 6, 20, 14, 30, 0)
        ),
        User(
            id=2,
            name="Bob Smith",
            email="bob@example.com", 
            status=Status.INACTIVE,
            tags=["user"],
            created_at=datetime(2023, 3, 10, 9, 15, 0)
            # last_login is None (default)
        )
    ]
    
    # Save data
    print("\n💾 Saving data...")
    db = JsonDB()
    for user in users:
        db.insert(user)
    
    db.save("simple_demo.json")
    print(f"✅ Saved {len(users)} users to simple_demo.json")
    
    # Load data - LOOK HOW SIMPLE THIS IS NOW! 🎉
    print("\n📁 Loading data with automatic discovery...")
    new_db = JsonDB()
    new_db.load("simple_demo.json")  # No dataclass mapping needed!
    print("✅ Data loaded automatically!")
    
    # Verify everything works
    print("\n🔍 Verifying loaded data...")
    loaded_users = new_db.get_all(User)
    
    for user in loaded_users:
        print(f"👤 {user.name} ({user.status.value})")
        print(f"   📧 {user.email}")
        print(f"   🏷️  Tags: {', '.join(user.tags)}")
        print(f"   📅 Created: {user.created_at.strftime('%Y-%m-%d')}")
        if user.last_login:
            print(f"   🕐 Last login: {user.last_login.strftime('%Y-%m-%d %H:%M')}")
        else:
            print(f"   🕐 Last login: Never")
        print()
    
    # Show type preservation
    user1 = new_db.get(User, 1)
    print("🔬 Type verification:")
    print(f"   user.status is Status enum: {isinstance(user1.status, Status)}")
    print(f"   user.created_at is datetime: {isinstance(user1.created_at, datetime)}")
    print(f"   user.tags is list: {isinstance(user1.tags, list)}")
    
    print("\n🎯 Key Benefits:")
    print("   ✨ No manual dataclass mapping required")
    print("   🔍 Automatic discovery in calling scope")
    print("   🛡️  Type safety and validation maintained")
    print("   📦 All datatypes properly converted")
    print("   🔄 Backward compatibility with manual method")
    
    # Clean up
    import os
    if os.path.exists("simple_demo.json"):
        os.unlink("simple_demo.json")
    
    print("\n🎉 Demo completed successfully!")


if __name__ == "__main__":
    main()
