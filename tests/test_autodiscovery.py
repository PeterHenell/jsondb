"""
Test automatic dataclass discovery in load method.
"""

import pytest
import tempfile
import os
from dataclasses import dataclass
from typing import Optional
from datetime import datetime
from src.jsondb import JsonDB


@dataclass
class AutoUser:
    """Test user for automatic discovery."""
    id: int
    name: str
    email: str
    created_at: datetime


@dataclass
class AutoProduct:
    """Test product for automatic discovery."""
    sku: str
    name: str
    price: float


class TestAutomaticDiscovery:
    """Test automatic dataclass discovery functionality."""
    
    def test_automatic_load_discovery(self):
        """Test that load() automatically discovers dataclasses."""
        # Create database and save data
        db = JsonDB()
        
        user = AutoUser(
            id=1,
            name="Test User", 
            email="test@example.com",
            created_at=datetime(2023, 6, 15, 10, 30, 0)
        )
        product = AutoProduct(sku="P001", name="Test Product", price=99.99)
        
        db.insert(user)
        db.insert(product)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            db.save(temp_file)
            
            # Create new database and load with automatic discovery
            new_db = JsonDB()
            new_db.load(temp_file)  # No dataclass map needed!
            
            # Verify data was loaded correctly
            loaded_user = new_db.get(AutoUser, 1)
            loaded_product = new_db.get(AutoProduct, "P001")
            
            assert loaded_user == user
            assert loaded_product == product
            assert isinstance(loaded_user.created_at, datetime)
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_manual_load_with_dataclasses(self):
        """Test that load_with_dataclasses() still works for manual specification."""
        # Create database and save data
        db = JsonDB()
        
        user = AutoUser(id=2, name="Manual User", email="manual@example.com", created_at=datetime.now())
        db.insert(user)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            db.save(temp_file)
            
            # Create new database and load with manual specification
            new_db = JsonDB()
            dataclass_map = {"AutoUser": AutoUser}
            new_db.load_with_dataclasses(temp_file, dataclass_map)
            
            # Verify data was loaded correctly
            loaded_user = new_db.get(AutoUser, 2)
            assert loaded_user == user
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_automatic_discovery_missing_dataclass_fails(self):
        """Test that automatic discovery fails gracefully when dataclass is missing."""
        # Create a JSON file with a table name that doesn't exist in scope
        test_data = {
            "tables": {"NonExistentTable": {"1": {"id": 1, "name": "test"}}},
            "primary_keys": {"NonExistentTable": "id"},
            "dataclass_names": {"NonExistentTable": "test.NonExistentTable"}
        }
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            import json
            json.dump(test_data, f)
            temp_file = f.name
        
        try:
            new_db = JsonDB()
            with pytest.raises(ValueError, match="Could not find dataclass"):
                new_db.load(temp_file)
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)


def test_from_another_module():
    """Test loading from a function in different module context."""
    from datetime import datetime
    
    @dataclass
    class LocalUser:
        id: int
        name: str
    
    # Create and save database
    db = JsonDB()
    user = LocalUser(id=1, name="Local Test")
    db.insert(user)
    
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
        temp_file = f.name
    
    try:
        db.save(temp_file)
        
        # Load in new database - should find LocalUser automatically
        new_db = JsonDB()
        new_db.load(temp_file)
        
        loaded_user = new_db.get(LocalUser, 1)
        assert loaded_user == user
        
    finally:
        if os.path.exists(temp_file):
            os.unlink(temp_file)
