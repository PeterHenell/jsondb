"""
Tests for JsonDB datatype validation and conversion.
"""

import pytest
from dataclasses import dataclass
from typing import List, Optional, Union
from datetime import datetime, date
from enum import Enum
from src.jsondb import JsonDB


class Status(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"


@dataclass
class ValidUser:
    """A user with all supported datatypes."""
    id: int
    name: str
    email: str
    age: Optional[int]
    active: bool
    score: float
    tags: List[str]
    created_at: datetime
    birth_date: date
    status: Status


@dataclass
class NestedAddress:
    """A nested dataclass for testing."""
    street: str
    city: str
    zipcode: str


@dataclass
class UserWithNested:
    """User with nested dataclass."""
    id: int
    name: str
    address: NestedAddress


@dataclass
class InvalidUser:
    """A user with unsupported datatypes."""
    id: int
    name: str
    data: dict  # This should fail validation


class UnsupportedCustomClass:
    """A non-dataclass that should fail validation."""
    def __init__(self, value):
        self.value = value


@dataclass
class UserWithUnsupportedField:
    """User with unsupported field type."""
    id: int
    name: str
    custom_obj: UnsupportedCustomClass  # This should fail


class TestDatatypeValidation:
    """Test datatype validation functionality."""
    
    def setup_method(self):
        """Set up a fresh database for each test."""
        self.db = JsonDB()
    
    def test_valid_basic_types(self):
        """Test that basic JSON-compatible types work."""
        user = ValidUser(
            id=1,
            name="John Doe",
            email="john@example.com",
            age=30,
            active=True,
            score=95.5,
            tags=["python", "database"],
            created_at=datetime(2023, 1, 15, 10, 30, 0),
            birth_date=date(1993, 5, 20),
            status=Status.ACTIVE
        )
        
        # Should insert without errors
        result = self.db.insert(user)
        assert result == user
        
        # Should retrieve correctly
        retrieved = self.db.get(ValidUser, 1)
        assert retrieved == user
        assert retrieved.created_at == user.created_at
        assert retrieved.birth_date == user.birth_date
        assert retrieved.status == user.status
        assert retrieved.tags == user.tags
    
    def test_optional_none_values(self):
        """Test that Optional fields with None values work."""
        user = ValidUser(
            id=2,
            name="Jane Doe",
            email="jane@example.com",
            age=None,  # Optional field set to None
            active=False,
            score=0.0,
            tags=[],
            created_at=datetime.now(),
            birth_date=date.today(),
            status=Status.INACTIVE
        )
        
        self.db.insert(user)
        retrieved = self.db.get(ValidUser, 2)
        assert retrieved == user
        assert retrieved.age is None
    
    def test_nested_dataclass(self):
        """Test that nested dataclasses work."""
        address = NestedAddress(
            street="123 Main St",
            city="Anytown",
            zipcode="12345"
        )
        user = UserWithNested(
            id=1,
            name="John Doe",
            address=address
        )
        
        self.db.insert(user)
        retrieved = self.db.get(UserWithNested, 1)
        assert retrieved == user
        assert retrieved.address.street == "123 Main St"
        assert retrieved.address.city == "Anytown"
    
    def test_unsupported_dict_type_fails(self):
        """Test that unsupported dict type fails validation."""
        with pytest.raises(ValueError, match="unsupported type"):
            user = InvalidUser(id=1, name="Test", data={})
            self.db.insert(user)
    
    def test_unsupported_custom_class_fails(self):
        """Test that unsupported custom class fails validation."""
        with pytest.raises(ValueError, match="unsupported type"):
            custom_obj = UnsupportedCustomClass("test")
            user = UserWithUnsupportedField(id=1, name="Test", custom_obj=custom_obj)
            self.db.insert(user)
    
    def test_save_and_load_with_special_types(self):
        """Test save/load functionality with datetime, date, and enum."""
        import tempfile
        import os
        
        user = ValidUser(
            id=1,
            name="Test User",
            email="test@example.com",
            age=25,
            active=True,
            score=87.5,
            tags=["tag1", "tag2"],
            created_at=datetime(2023, 6, 15, 14, 30, 45),
            birth_date=date(1998, 3, 10),
            status=Status.PENDING
        )
        
        self.db.insert(user)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            self.db.save(temp_file)
            
            # Load in new database
            new_db = JsonDB()
            new_db.load(temp_file)
            
            # Verify all data types are preserved
            loaded_user = new_db.get(ValidUser, 1)
            assert loaded_user == user
            assert isinstance(loaded_user.created_at, datetime)
            assert isinstance(loaded_user.birth_date, date)
            assert isinstance(loaded_user.status, Status)
            assert loaded_user.status == Status.PENDING
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)


class TestDatatypeConversion:
    """Test specific datatype conversion scenarios."""
    
    def setup_method(self):
        """Set up a fresh database for each test."""
        self.db = JsonDB()
    
    def test_datetime_conversion(self):
        """Test datetime field conversion."""
        @dataclass
        class Event:
            id: int
            name: str
            timestamp: datetime
        
        event = Event(id=1, name="Test Event", timestamp=datetime(2023, 12, 25, 15, 30, 0))
        self.db.insert(event)
        
        retrieved = self.db.get(Event, 1)
        assert retrieved == event
        assert isinstance(retrieved.timestamp, datetime)
        assert retrieved.timestamp.year == 2023
        assert retrieved.timestamp.month == 12
        assert retrieved.timestamp.day == 25
    
    def test_date_conversion(self):
        """Test date field conversion."""
        @dataclass
        class Task:
            id: int
            title: str
            due_date: date
        
        task = Task(id=1, title="Test Task", due_date=date(2023, 6, 15))
        self.db.insert(task)
        
        retrieved = self.db.get(Task, 1)
        assert retrieved == task
        assert isinstance(retrieved.due_date, date)
    
    def test_enum_conversion(self):
        """Test enum field conversion."""
        @dataclass
        class Order:
            id: int
            status: Status
            amount: float
        
        order = Order(id=1, status=Status.PENDING, amount=99.99)
        self.db.insert(order)
        
        retrieved = self.db.get(Order, 1)
        assert retrieved == order
        assert isinstance(retrieved.status, Status)
        assert retrieved.status == Status.PENDING
    
    def test_list_of_strings(self):
        """Test list of strings conversion."""
        @dataclass
        class Article:
            id: int
            title: str
            tags: List[str]
        
        article = Article(id=1, title="Test Article", tags=["python", "database", "json"])
        self.db.insert(article)
        
        retrieved = self.db.get(Article, 1)
        assert retrieved == article
        assert isinstance(retrieved.tags, list)
        assert all(isinstance(tag, str) for tag in retrieved.tags)
    
    def test_optional_with_value(self):
        """Test Optional field with actual value."""
        @dataclass
        class Profile:
            id: int
            name: str
            bio: Optional[str]
        
        profile = Profile(id=1, name="Test User", bio="This is a bio")
        self.db.insert(profile)
        
        retrieved = self.db.get(Profile, 1)
        assert retrieved == profile
        assert retrieved.bio == "This is a bio"
    
    def test_optional_with_none(self):
        """Test Optional field with None value."""
        @dataclass
        class Profile:
            id: int
            name: str
            bio: Optional[str]
        
        profile = Profile(id=1, name="Test User", bio=None)
        self.db.insert(profile)
        
        retrieved = self.db.get(Profile, 1)
        assert retrieved == profile
        assert retrieved.bio is None
