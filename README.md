# JsonDB - A Simple Python Database with JSON Storage

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)

JsonDB is a lightweight, file-based database for Python that stores data as JSON. It's designed to work seamlessly with Python dataclasses and provides a simple API for basic database operations.

## Features

- **Dataclass Integration**: Works exclusively with Python `@dataclass` annotated classes
- **JSON Storage**: Persists data in a human-readable JSON format
- **In-Memory Operations**: Fast operations with data stored in memory
- **Simple API**: Supports Insert, Update, Delete, Get, and GetAll operations
- **Primary Key Management**: Automatically uses the first field as primary key
- **Query Support**: GetAll supports predicates for filtering
- **Type Safety**: Maintains dataclass structure and type information
- **Datatype Validation**: Only allows JSON-compatible and convertible types

## Installation

1. Clone or copy this project to your local machine
2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```
3. Install dependencies (optional, for development):
   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

```python
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime, date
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
    age: Optional[int]
    tags: List[str]
    created_at: datetime
    birth_date: date
    status: Status
    active: bool = True

# Create database
db = JsonDB()

# Insert records
user = User(
    id=1, 
    name="Alice", 
    email="alice@example.com",
    age=30,
    tags=["python", "database"],
    created_at=datetime.now(),
    birth_date=date(1993, 5, 15),
    status=Status.ACTIVE
)

db.insert(user)

# Get a record  
retrieved_user = db.get(User, 1)
print(retrieved_user)

# Save to file
db.save("my_database.json")

# Load from file (automatic dataclass discovery!)
new_db = JsonDB()
new_db.load("my_database.json")
```

## API Reference

### JsonDB Class

#### `__init__()`
Creates a new empty database instance.

#### `insert(obj: T) -> T`
Inserts a new dataclass instance into the database.
- **Parameters**: `obj` - A dataclass instance
- **Returns**: The inserted object
- **Raises**: `ValueError` if object is not a dataclass or primary key already exists

#### `update(obj: T) -> T`
Updates an existing record in the database.
- **Parameters**: `obj` - A dataclass instance with existing primary key
- **Returns**: The updated object  
- **Raises**: `ValueError` if object is not a dataclass or primary key doesn't exist

#### `delete(cls: Type[T], primary_key: Any) -> bool`
Deletes a record from the database.
- **Parameters**: 
  - `cls` - The dataclass type
  - `primary_key` - The primary key value
- **Returns**: `True` if deleted, `False` if not found

#### `get(cls: Type[T], primary_key: Any) -> Optional[T]`
Retrieves a single record by primary key.
- **Parameters**:
  - `cls` - The dataclass type
  - `primary_key` - The primary key value
- **Returns**: The dataclass instance or `None` if not found

#### `get_all(cls: Type[T], predicate: Optional[Callable[[T], bool]] = None) -> List[T]`
Retrieves all records of a specific type, optionally filtered.
- **Parameters**:
  - `cls` - The dataclass type
  - `predicate` - Optional filter function
- **Returns**: List of matching dataclass instances

#### `save(filename: Union[str, Path])`
Saves the entire database to a JSON file.
- **Parameters**: `filename` - Path to save the JSON file

#### `load(filename: Union[str, Path])`
Loads a database from a JSON file with automatic dataclass discovery.
- **Parameters**: `filename` - Path to the JSON file
- **Auto-Discovery**: Automatically finds matching dataclasses in the calling scope

#### `load_with_dataclasses(filename: Union[str, Path], dataclasses: Dict[str, Type])`
Loads a database from a JSON file with manually specified dataclasses.
- **Parameters**:
  - `filename` - Path to the JSON file
  - `dataclasses` - Dict mapping table names to dataclass types
- **Use Case**: When automatic discovery doesn't work or for explicit control

#### `clear()`
Removes all data from the database.

## Important Notes

### Supported Datatypes

JsonDB validates that all dataclass fields use JSON-compatible or easily convertible types:

#### ✅ **Supported Basic Types**
- `int`, `float`, `str`, `bool`, `None`

#### ✅ **Supported Date/Time Types** 
- `datetime.datetime` - converted to/from ISO format strings
- `datetime.date` - converted to/from ISO format strings

#### ✅ **Supported Generic Types**
- `List[T]` - where T is a supported type
- `Optional[T]` - equivalent to `Union[T, None]`
- `Union[T1, T2, ...]` - where all types are supported

#### ✅ **Supported Custom Types**
- `Enum` classes - stored as their `.value`
- Nested `@dataclass` instances

#### ❌ **Unsupported Types**
- `dict`, `set`, `tuple` (not JSON-compatible)
- `bytes`, `bytearray` 
- Custom classes (non-dataclass, non-enum)
- Complex numbers
- Functions, lambdas

#### **Example of Supported Types**
```python
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime, date
from enum import Enum

class Priority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3

@dataclass
class Address:
    street: str
    city: str
    zipcode: str

@dataclass
class Task:
    id: int                           # ✅ Basic type
    title: str                        # ✅ Basic type
    description: Optional[str]        # ✅ Optional type
    priority: Priority               # ✅ Enum type
    tags: List[str]                  # ✅ List of basic type
    due_date: date                   # ✅ Date type
    created_at: datetime             # ✅ Datetime type
    completed: bool                  # ✅ Basic type
    address: Address                 # ✅ Nested dataclass
```

### Automatic Dataclass Discovery

The `load()` method automatically discovers dataclasses that match the table names in your JSON file by searching:

1. **Local scope** - Variables and classes in the calling function
2. **Global scope** - Module-level classes and imports  
3. **Imported modules** - Classes from imported modules

```python
from dataclasses import dataclass
from src.jsondb import JsonDB

@dataclass
class User:
    id: int
    name: str

@dataclass  
class Product:
    id: str
    name: str
    price: float

# Save data
db = JsonDB()
db.insert(User(1, "Alice"))
db.insert(Product("P001", "Laptop", 999.99))
db.save("data.json")

# Load data - no need to specify dataclasses!
new_db = JsonDB()
new_db.load("data.json")  # Automatically finds User and Product classes
```

**When Automatic Discovery Fails:**
If dataclasses can't be found automatically, use the manual method:
```python
# Manual specification when needed
dataclass_map = {"User": User, "Product": Product}
new_db.load_with_dataclasses("data.json", dataclass_map)
```

### Primary Keys
- The **first field** of each dataclass is automatically used as the primary key
- Primary keys must be unique within each table
- Supported primary key types: `int`, `float`, `str`

### Dataclass Requirements
- Only classes decorated with `@dataclass` can be stored
- Dataclasses must have at least one field
- All field types must be from the supported datatypes list above
- Type validation occurs during the first insert/update operation

### File Format
The database saves data in JSON format with this structure:
```json
{
  "tables": {
    "TableName": {
      "primary_key_value": {"field1": "value1", "field2": "value2"}
    }
  },
  "primary_keys": {
    "TableName": "field_name"
  },
  "dataclass_names": {
    "TableName": "module.ClassName"
  }
}
```

## Examples

See `example.py` for a comprehensive example demonstrating all features.

## Running Tests

```bash
python -m pytest tests/ -v
```

## Limitations

- No complex relationships or joins
- No indexing beyond primary keys  
- No transactions or concurrent access control
- All data must fit in memory
- Limited to JSON-serializable data types

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

### Why MIT License?

The MIT License allows you to:
- ✅ Use the code commercially or personally
- ✅ Modify and distribute the code
- ✅ Include it in proprietary software
- ✅ Sublicense under different terms

**Requirements:**
- Include the original license and copyright notice
- Credit the original authors

This ensures the code remains free and accessible while allowing maximum flexibility for reuse and repackaging.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

## Acknowledgments

- Built with Python's `dataclasses` module
- Uses JSON for human-readable data storage  
- Inspired by simple database needs in Python projects
