"""
Tests for the JsonDB database.
"""

import pytest
import tempfile
import os
from dataclasses import dataclass
from typing import Optional
from src.jsondb import JsonDB


@dataclass
class User:
    id: int
    name: str
    email: str
    active: bool = True


@dataclass
class Product:
    sku: str
    name: str
    price: float


class TestJsonDB:
    """Test cases for JsonDB functionality."""
    
    def setup_method(self):
        """Set up a fresh database for each test."""
        self.db = JsonDB()
    
    def test_insert_single_record(self):
        """Test inserting a single record."""
        user = User(id=1, name="Test User", email="test@example.com")
        result = self.db.insert(user)
        
        assert result == user
        assert self.db.get(User, 1) == user
    
    def test_insert_duplicate_primary_key_fails(self):
        """Test that inserting duplicate primary key fails."""
        user1 = User(id=1, name="User 1", email="user1@example.com")
        user2 = User(id=1, name="User 2", email="user2@example.com")
        
        self.db.insert(user1)
        
        with pytest.raises(ValueError, match="already exists"):
            self.db.insert(user2)
    
    def test_insert_non_dataclass_fails(self):
        """Test that inserting non-dataclass fails."""
        with pytest.raises(ValueError, match="must be a dataclass"):
            self.db.insert({"id": 1, "name": "Not a dataclass"})
    
    def test_get_existing_record(self):
        """Test getting an existing record."""
        user = User(id=1, name="Test User", email="test@example.com")
        self.db.insert(user)
        
        retrieved = self.db.get(User, 1)
        assert retrieved == user
    
    def test_get_nonexistent_record(self):
        """Test getting a non-existent record returns None."""
        result = self.db.get(User, 999)
        assert result is None
    
    def test_get_from_nonexistent_table(self):
        """Test getting from a non-existent table returns None."""
        result = self.db.get(Product, "SKU001")
        assert result is None
    
    def test_update_existing_record(self):
        """Test updating an existing record."""
        user = User(id=1, name="Original Name", email="test@example.com")
        self.db.insert(user)
        
        user.name = "Updated Name"
        result = self.db.update(user)
        
        assert result == user
        retrieved = self.db.get(User, 1)
        assert retrieved.name == "Updated Name"
    
    def test_update_nonexistent_record_fails(self):
        """Test that updating non-existent record fails."""
        user = User(id=999, name="Non-existent", email="test@example.com")
        
        with pytest.raises(ValueError, match="does not exist"):
            self.db.update(user)
    
    def test_update_non_dataclass_fails(self):
        """Test that updating non-dataclass fails."""
        with pytest.raises(ValueError, match="must be a dataclass"):
            self.db.update({"id": 1, "name": "Not a dataclass"})
    
    def test_delete_existing_record(self):
        """Test deleting an existing record."""
        user = User(id=1, name="Test User", email="test@example.com")
        self.db.insert(user)
        
        result = self.db.delete(User, 1)
        assert result is True
        
        # Verify record is deleted
        assert self.db.get(User, 1) is None
    
    def test_delete_nonexistent_record(self):
        """Test deleting a non-existent record returns False."""
        result = self.db.delete(User, 999)
        assert result is False
    
    def test_delete_from_nonexistent_table(self):
        """Test deleting from non-existent table returns False."""
        result = self.db.delete(Product, "SKU001")
        assert result is False
    
    def test_get_all_empty_table(self):
        """Test getting all records from empty table."""
        result = self.db.get_all(User)
        assert result == []
    
    def test_get_all_with_records(self):
        """Test getting all records from populated table."""
        user1 = User(id=1, name="User 1", email="user1@example.com")
        user2 = User(id=2, name="User 2", email="user2@example.com")
        user3 = User(id=3, name="User 3", email="user3@example.com")
        
        self.db.insert(user1)
        self.db.insert(user2)
        self.db.insert(user3)
        
        result = self.db.get_all(User)
        assert len(result) == 3
        assert user1 in result
        assert user2 in result
        assert user3 in result
    
    def test_get_all_with_predicate(self):
        """Test getting all records with a filter predicate."""
        user1 = User(id=1, name="Active User", email="active@example.com", active=True)
        user2 = User(id=2, name="Inactive User", email="inactive@example.com", active=False)
        user3 = User(id=3, name="Another Active", email="active2@example.com", active=True)
        
        self.db.insert(user1)
        self.db.insert(user2)
        self.db.insert(user3)
        
        active_users = self.db.get_all(User, lambda u: u.active)
        assert len(active_users) == 2
        assert user1 in active_users
        assert user3 in active_users
        assert user2 not in active_users
    
    def test_multiple_tables(self):
        """Test working with multiple different dataclass types."""
        user = User(id=1, name="Test User", email="test@example.com")
        product = Product(sku="SKU001", name="Test Product", price=99.99)
        
        self.db.insert(user)
        self.db.insert(product)
        
        assert self.db.get(User, 1) == user
        assert self.db.get(Product, "SKU001") == product
        
        users = self.db.get_all(User)
        products = self.db.get_all(Product)
        
        assert len(users) == 1
        assert len(products) == 1
    
    def test_save_and_load_database(self):
        """Test saving and loading database to/from JSON file."""
        # Create test data
        user = User(id=1, name="Test User", email="test@example.com")
        product = Product(sku="SKU001", name="Test Product", price=99.99)
        
        self.db.insert(user)
        self.db.insert(product)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            self.db.save(temp_file)
            
            # Create new database and load
            new_db = JsonDB()
            new_db.load(temp_file)
            
            # Verify data was loaded correctly
            loaded_user = new_db.get(User, 1)
            loaded_product = new_db.get(Product, "SKU001")
            
            assert loaded_user == user
            assert loaded_product == product
            
        finally:
            # Clean up temp file
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_load_nonexistent_file_fails(self):
        """Test loading from non-existent file fails."""
        with pytest.raises(FileNotFoundError):
            self.db.load("nonexistent.json")
    
    def test_clear_database(self):
        """Test clearing all data from database."""
        user = User(id=1, name="Test User", email="test@example.com")
        product = Product(sku="SKU001", name="Test Product", price=99.99)
        
        self.db.insert(user)
        self.db.insert(product)
        
        # Verify data exists
        assert len(self.db.get_all(User)) == 1
        assert len(self.db.get_all(Product)) == 1
        
        # Clear database
        self.db.clear()
        
        # Verify data is cleared
        assert len(self.db.get_all(User)) == 0
        assert len(self.db.get_all(Product)) == 0


class TestJsonDBEdgeCases:
    """Test edge cases and error conditions."""
    
    def setup_method(self):
        """Set up a fresh database for each test."""
        self.db = JsonDB()
    
    def test_dataclass_without_fields_fails(self):
        """Test that dataclass without fields fails."""
        @dataclass
        class EmptyClass:
            pass
        
        obj = EmptyClass()
        with pytest.raises(ValueError, match="must have at least one field"):
            self.db.insert(obj)
    
    def test_primary_key_field_detection(self):
        """Test that first field is used as primary key."""
        @dataclass
        class CustomUser:
            user_id: int  # This should be the primary key
            name: str
            email: str
        
        user = CustomUser(user_id=123, name="Test", email="test@example.com")
        self.db.insert(user)
        
        # Should be able to retrieve by user_id (first field)
        retrieved = self.db.get(CustomUser, 123)
        assert retrieved == user
