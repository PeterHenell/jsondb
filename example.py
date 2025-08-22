"""
Example usage of the JsonDB database.

This example demonstrates how to use the JsonDB with dataclasses.
"""

from dataclasses import dataclass
from typing import Optional
from src.jsondb import JsonDB


@dataclass
class User:
    id: int
    name: str
    email: str
    age: Optional[int] = None


@dataclass
class Product:
    id: str
    name: str
    price: float
    category: str


def main():
    """Demonstrate the JsonDB functionality."""
    # Create a new database instance
    db = JsonDB()
    
    print("=== JsonDB Example ===\n")
    
    # Create some users
    user1 = User(id=1, name="Alice Johnson", email="alice@example.com", age=30)
    user2 = User(id=2, name="Bob Smith", email="bob@example.com", age=25)
    user3 = User(id=3, name="Carol Brown", email="carol@example.com")
    
    # Insert users
    print("Inserting users...")
    db.insert(user1)
    db.insert(user2)
    db.insert(user3)
    
    # Create some products
    product1 = Product(id="P001", name="Laptop", price=999.99, category="Electronics")
    product2 = Product(id="P002", name="Book", price=19.99, category="Education")
    
    # Insert products
    print("Inserting products...")
    db.insert(product1)
    db.insert(product2)
    
    # Get all users
    print("\nAll users:")
    all_users = db.get_all(User)
    for user in all_users:
        print(f"  {user.id}: {user.name} ({user.email})")
    
    # Get a specific user
    print("\nGetting user with id=1:")
    user = db.get(User, 1)
    if user:
        print(f"  Found: {user.name}")
    
    # Get users with a filter
    print("\nUsers over 25 years old:")
    older_users = db.get_all(User, lambda u: u.age is not None and u.age > 25)
    for user in older_users:
        print(f"  {user.name} (age: {user.age})")
    
    # Update a user
    print("\nUpdating user 2...")
    user2.age = 26
    db.update(user2)
    
    updated_user = db.get(User, 2)
    if updated_user:
        print(f"  Updated age: {updated_user.age}")
    
    # Save to file
    print("\nSaving database to file...")
    db.save("example_database.json")
    print("  Database saved to example_database.json")
    
    # Create a new database instance and load from file
    print("\nLoading database from file...")
    new_db = JsonDB()
    new_db.load("example_database.json")
    
    # Verify data was loaded
    loaded_users = new_db.get_all(User)
    print(f"  Loaded {len(loaded_users)} users from file")
    
    # Delete a user
    print("\nDeleting user with id=3...")
    deleted = db.delete(User, 3)
    print(f"  Deleted: {deleted}")
    
    remaining_users = db.get_all(User)
    print(f"  Remaining users: {len(remaining_users)}")
    
    # Try to insert duplicate (should fail)
    print("\nTrying to insert duplicate user...")
    try:
        duplicate_user = User(id=1, name="Duplicate", email="dup@example.com")
        db.insert(duplicate_user)
    except ValueError as e:
        print(f"  Error (expected): {e}")
    
    print("\n=== Example completed ===")


if __name__ == "__main__":
    main()
