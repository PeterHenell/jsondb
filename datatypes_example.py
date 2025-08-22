"""
Example demonstrating supported datatypes in JsonDB.

This example shows all the supported datatypes and how they are
handled during save/load operations.
"""

from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime, date
from enum import Enum
from src.jsondb import JsonDB


class Priority(Enum):
    """Example enum for priority levels."""
    LOW = 1
    MEDIUM = 2
    HIGH = 3


class Status(Enum):
    """Example enum for status values."""
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


@dataclass
class Address:
    """Nested dataclass example."""
    street: str
    city: str
    zipcode: str
    country: str = "USA"


@dataclass
class Task:
    """Task with all supported datatypes."""
    id: int                           # Primary key (basic type)
    title: str                        # Basic string
    description: Optional[str]        # Optional string
    priority: Priority               # Enum (integer values)
    status: Status                   # Enum (string values)
    tags: List[str]                  # List of strings
    due_date: date                   # Date type
    created_at: datetime             # Datetime type
    completed: bool                  # Boolean
    progress: float                  # Float
    address: Optional[Address]       # Optional nested dataclass


@dataclass
class UnsupportedExample:
    """Example of what NOT to do - unsupported types."""
    id: int
    name: str
    # data: dict  # ❌ Would fail validation
    # metadata: set  # ❌ Would fail validation
    # custom_obj: object  # ❌ Would fail validation


def main():
    """Demonstrate supported datatypes."""
    print("=== JsonDB Datatype Support Example ===\n")
    
    # Create database
    db = JsonDB()
    
    # Create sample data with all supported types
    address = Address(
        street="123 Main St",
        city="Anytown",
        zipcode="12345"
    )
    
    task1 = Task(
        id=1,
        title="Complete JsonDB Implementation",
        description="Build a JSON-based database for Python dataclasses",
        priority=Priority.HIGH,
        status=Status.PUBLISHED,
        tags=["python", "database", "json", "dataclass"],
        due_date=date(2023, 12, 31),
        created_at=datetime(2023, 6, 15, 9, 30, 0),
        completed=True,
        progress=100.0,
        address=address
    )
    
    task2 = Task(
        id=2,
        title="Write Documentation",
        description=None,  # Optional field set to None
        priority=Priority.MEDIUM,
        status=Status.DRAFT,
        tags=["documentation"],
        due_date=date(2024, 1, 15),
        created_at=datetime.now(),
        completed=False,
        progress=45.5,
        address=None  # Optional nested dataclass set to None
    )
    
    # Insert tasks
    print("Inserting tasks with various datatypes...")
    db.insert(task1)
    db.insert(task2)
    
    print(f"✅ Task 1 - ID: {task1.id}, Priority: {task1.priority.name}, Status: {task1.status.value}")
    print(f"✅ Task 2 - ID: {task2.id}, Description: {task2.description}, Address: {task2.address}")
    
    # Demonstrate type preservation
    print("\nRetrieving and verifying types...")
    retrieved_task1 = db.get(Task, 1)
    
    print(f"Title type: {type(retrieved_task1.title).__name__}")
    print(f"Priority type: {type(retrieved_task1.priority).__name__}")
    print(f"Due date type: {type(retrieved_task1.due_date).__name__}")
    print(f"Created at type: {type(retrieved_task1.created_at).__name__}")
    print(f"Tags type: {type(retrieved_task1.tags).__name__}")
    print(f"Address type: {type(retrieved_task1.address).__name__}")
    
    # Test filtering with different types
    print("\nFiltering by different criteria...")
    
    # Filter by enum value
    high_priority_tasks = db.get_all(Task, lambda t: t.priority == Priority.HIGH)
    print(f"High priority tasks: {len(high_priority_tasks)}")
    
    # Filter by date
    recent_tasks = db.get_all(Task, lambda t: t.created_at.year >= 2023)
    print(f"Tasks created in 2023 or later: {len(recent_tasks)}")
    
    # Filter by completion status
    completed_tasks = db.get_all(Task, lambda t: t.completed)
    print(f"Completed tasks: {len(completed_tasks)}")
    
    # Filter by optional field
    tasks_with_description = db.get_all(Task, lambda t: t.description is not None)
    print(f"Tasks with description: {len(tasks_with_description)}")
    
    # Save to file
    print("\nSaving database with type conversion...")
    db.save("datatypes_example.json")
    
    # Show the JSON structure (formatted for readability)
    with open("datatypes_example.json", 'r') as f:
        import json
        saved_data = json.load(f)
        print("\nSample of saved JSON structure:")
        task_data = saved_data["tables"]["Task"]["1"]
        for key, value in task_data.items():
            print(f"  {key}: {value} ({type(value).__name__})")
    
    # Load in new database and verify types are preserved
    print("\nLoading database and verifying type preservation...")
    new_db = JsonDB()
    new_db.load("datatypes_example.json")
    
    loaded_task = new_db.get(Task, 1)
    
    # Verify all types are correctly restored
    assert isinstance(loaded_task.id, int)
    assert isinstance(loaded_task.title, str)
    assert isinstance(loaded_task.priority, Priority)
    assert isinstance(loaded_task.status, Status)
    assert isinstance(loaded_task.due_date, date)
    assert isinstance(loaded_task.created_at, datetime)
    assert isinstance(loaded_task.tags, list)
    assert isinstance(loaded_task.completed, bool)
    assert isinstance(loaded_task.progress, float)
    assert isinstance(loaded_task.address, Address)
    
    print("✅ All datatypes preserved correctly after save/load!")
    
    # Demonstrate validation error
    print("\nTesting datatype validation...")
    try:
        @dataclass
        class InvalidTask:
            id: int
            name: str
            metadata: dict  # ❌ Not supported
        
        invalid_task = InvalidTask(id=1, name="Invalid", metadata={})
        db.insert(invalid_task)
    except ValueError as e:
        print(f"✅ Validation error caught: {e}")
    
    print("\n=== Datatype Example completed ===")


if __name__ == "__main__":
    main()
