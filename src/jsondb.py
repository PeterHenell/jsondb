"""
JSON Database - A simple database that stores data in JSON format.

This module provides a database implementation that stores dataclass instances
in memory and persists them to a JSON file.

Copyright (c) 2025 JsonDB Contributors
Licensed under the MIT License - see LICENSE file for details.
"""

import json
import os
import inspect
from dataclasses import dataclass, fields, is_dataclass, asdict
from typing import Dict, List, Any, Optional, TypeVar, Type, Callable, Union, get_origin, get_args
from pathlib import Path
from datetime import datetime, date
from enum import Enum

T = TypeVar('T')


class JsonDB:
    """
    A simple database that stores dataclass instances in JSON format.
    
    The database maintains tables in memory as dictionaries and can save/load
    the entire database to/from a JSON file.
    """
    
    def __init__(self):
        """Initialize an empty database."""
        self._tables: Dict[str, Dict[Any, Any]] = {}
        self._primary_keys: Dict[str, str] = {}
        self._dataclass_registry: Dict[str, Type] = {}
        
        # Supported JSON-compatible types
        self._supported_types = {
            int, float, str, bool, type(None),
            datetime, date,  # Will be converted to ISO format strings
        }
        
        # Supported generic types (List, Optional, etc.)
        self._supported_generic_origins = {
            list, List, Optional, Union
        }
    
    def _get_table_name(self, cls: Type) -> str:
        """Get the table name for a dataclass (uses the class name)."""
        if not is_dataclass(cls):
            raise ValueError(f"Class {cls.__name__} must be a dataclass")
        return cls.__name__
    
    def _get_primary_key_field(self, cls: Type) -> str:
        """
        Get the primary key field for a dataclass.
        Uses the first field as primary key by default.
        """
        if not is_dataclass(cls):
            raise ValueError(f"Class {cls.__name__} must be a dataclass")
        
        class_fields = fields(cls)
        if not class_fields:
            raise ValueError(f"Dataclass {cls.__name__} must have at least one field")
        
        # Use the first field as primary key
        return class_fields[0].name
    
    def _validate_field_type(self, field_type: Type, field_name: str) -> bool:
        """
        Validate that a field type is JSON-compatible.
        
        Args:
            field_type: The type annotation of the field
            field_name: Name of the field (for error messages)
            
        Returns:
            True if valid
            
        Raises:
            ValueError: If the type is not JSON-compatible
        """
        # Handle basic types
        if field_type in self._supported_types:
            return True
        
        # Handle Enum types
        if isinstance(field_type, type) and issubclass(field_type, Enum):
            return True
        
        # Handle generic types (Optional, List, Union, etc.)
        origin = get_origin(field_type)
        if origin is not None:
            if origin not in self._supported_generic_origins:
                raise ValueError(
                    f"Generic type {origin} in field '{field_name}' is not supported. "
                    f"Supported generic types: {self._supported_generic_origins}"
                )
            
            # Validate the type arguments recursively
            args = get_args(field_type)
            for arg in args:
                if arg != type(None):  # Skip None type in Optional/Union
                    self._validate_field_type(arg, field_name)
            
            return True
        
        # Handle nested dataclasses
        if is_dataclass(field_type):
            self._validate_dataclass_fields(field_type)
            return True
        
        # Type not supported
        raise ValueError(
            f"Field '{field_name}' has unsupported type '{field_type}'. "
            f"Supported types: {self._supported_types}, List[T], Optional[T], Enum, or nested dataclasses"
        )
    
    def _validate_dataclass_fields(self, cls: Type):
        """
        Validate that all fields in a dataclass have JSON-compatible types.
        
        Args:
            cls: The dataclass to validate
            
        Raises:
            ValueError: If any field has an unsupported type
        """
        if not is_dataclass(cls):
            raise ValueError(f"Class {cls.__name__} must be a dataclass")
        
        class_fields = fields(cls)
        for field in class_fields:
            self._validate_field_type(field.type, field.name)
    
    def _register_dataclass(self, cls: Type):
        """Register a dataclass with the database."""
        # Validate that all fields are JSON-compatible
        self._validate_dataclass_fields(cls)
        
        table_name = self._get_table_name(cls)
        primary_key = self._get_primary_key_field(cls)
        
        if table_name not in self._tables:
            self._tables[table_name] = {}
        
        self._primary_keys[table_name] = primary_key
        self._dataclass_registry[table_name] = cls
    
    def _get_primary_key_value(self, obj: Any) -> Any:
        """Get the primary key value from a dataclass instance."""
        if not is_dataclass(obj):
            raise ValueError("Object must be a dataclass instance")
        
        table_name = self._get_table_name(type(obj))
        primary_key_field = self._primary_keys[table_name]
        
        return getattr(obj, primary_key_field)
    
    def _convert_to_json_compatible(self, obj: Any) -> Any:
        """
        Convert dataclass instance to JSON-compatible dictionary.
        
        Args:
            obj: Dataclass instance to convert
            
        Returns:
            JSON-compatible dictionary
        """
        data = asdict(obj)
        return self._convert_values_to_json(data)
    
    def _convert_values_to_json(self, data: Any) -> Any:
        """
        Recursively convert values to JSON-compatible format.
        
        Args:
            data: Data to convert
            
        Returns:
            JSON-compatible data
        """
        if isinstance(data, dict):
            return {key: self._convert_values_to_json(value) for key, value in data.items()}
        elif isinstance(data, list):
            return [self._convert_values_to_json(item) for item in data]
        elif isinstance(data, (datetime, date)):
            return data.isoformat()
        elif isinstance(data, Enum):
            return data.value
        else:
            return data
    
    def _convert_from_json(self, data: Any, target_type: Type) -> Any:
        """
        Convert data from JSON format back to original types.
        
        Args:
            data: JSON data to convert
            target_type: Target type to convert to
            
        Returns:
            Converted data
        """
        if data is None:
            return None
        
        # Handle datetime conversion
        if target_type == datetime and isinstance(data, str):
            return datetime.fromisoformat(data)
        elif target_type == date and isinstance(data, str):
            return date.fromisoformat(data)
        
        # Handle Enum conversion
        if isinstance(target_type, type) and issubclass(target_type, Enum):
            return target_type(data)
        
        # Handle generic types
        origin = get_origin(target_type)
        if origin is not None:
            args = get_args(target_type)
            
            if origin in (list, List):
                if isinstance(data, list) and args:
                    return [self._convert_from_json(item, args[0]) for item in data]
                return data
            
            elif origin in (Union, Optional):
                # For Union/Optional, try to convert with the first non-None type
                for arg_type in args:
                    if arg_type != type(None):
                        try:
                            return self._convert_from_json(data, arg_type)
                        except (ValueError, TypeError):
                            continue
                return data
        
        # Handle nested dataclasses
        if is_dataclass(target_type) and isinstance(data, dict):
            # Convert dictionary back to dataclass with proper type conversion
            field_types = {f.name: f.type for f in fields(target_type)}
            converted_data = {}
            for key, value in data.items():
                if key in field_types:
                    converted_data[key] = self._convert_from_json(value, field_types[key])
                else:
                    converted_data[key] = value
            return target_type(**converted_data)
        
        return data
    
    def _discover_dataclasses(self, table_names: List[str], caller_frame=None) -> Dict[str, Type]:
        """
        Automatically discover dataclasses that match table names.
        
        Args:
            table_names: List of table names to find matching dataclasses for
            caller_frame: Frame of the calling function (for namespace access)
            
        Returns:
            Dictionary mapping table names to dataclass types
        """
        discovered = {}
        
        # Get the caller's frame (the function that called load())
        if caller_frame is None:
            caller_frame = inspect.currentframe().f_back.f_back
        
        # Search in caller's local and global namespaces
        search_namespaces = [
            caller_frame.f_locals,
            caller_frame.f_globals,
        ]
        
        # Also search in imported modules in the caller's globals
        for name, obj in caller_frame.f_globals.items():
            if inspect.ismodule(obj):
                if hasattr(obj, '__dict__'):
                    search_namespaces.append(obj.__dict__)
        
        for table_name in table_names:
            found = False
            
            # Search through all namespaces
            for namespace in search_namespaces:
                if table_name in namespace:
                    candidate = namespace[table_name]
                    if inspect.isclass(candidate) and is_dataclass(candidate):
                        discovered[table_name] = candidate
                        found = True
                        break
            
            if not found:
                # Try case-insensitive search as fallback
                for namespace in search_namespaces:
                    for name, obj in namespace.items():
                        if (name.lower() == table_name.lower() and 
                            inspect.isclass(obj) and is_dataclass(obj)):
                            discovered[table_name] = obj
                            found = True
                            break
                    if found:
                        break
            
            if not found:
                raise ValueError(
                    f"Could not find dataclass '{table_name}' in the current scope. "
                    f"Make sure the dataclass is imported or defined in the same module/scope "
                    f"where load() is called, or use load_with_dataclasses() to specify them manually."
                )
        
        return discovered
    
    def insert(self, obj: T) -> T:
        """
        Insert a new record into the database.
        
        Args:
            obj: A dataclass instance to insert
            
        Returns:
            The inserted object
            
        Raises:
            ValueError: If the object is not a dataclass or if primary key already exists
        """
        if not is_dataclass(obj):
            raise ValueError("Object must be a dataclass instance")
        
        self._register_dataclass(type(obj))
        
        table_name = self._get_table_name(type(obj))
        primary_key_value = self._get_primary_key_value(obj)
        
        # Check for duplicate primary key
        if primary_key_value in self._tables[table_name]:
            raise ValueError(f"Record with primary key '{primary_key_value}' already exists")
        
        # Store the object as a JSON-compatible dictionary
        self._tables[table_name][primary_key_value] = self._convert_to_json_compatible(obj)
        
        return obj
    
    def update(self, obj: T) -> T:
        """
        Update an existing record in the database.
        
        Args:
            obj: A dataclass instance to update
            
        Returns:
            The updated object
            
        Raises:
            ValueError: If the object is not a dataclass or if primary key doesn't exist
        """
        if not is_dataclass(obj):
            raise ValueError("Object must be a dataclass instance")
        
        self._register_dataclass(type(obj))
        
        table_name = self._get_table_name(type(obj))
        primary_key_value = self._get_primary_key_value(obj)
        
        # Check if record exists
        if primary_key_value not in self._tables[table_name]:
            raise ValueError(f"Record with primary key '{primary_key_value}' does not exist")
        
        # Update the object with JSON conversion
        self._tables[table_name][primary_key_value] = self._convert_to_json_compatible(obj)
        
        return obj
    
    def delete(self, cls: Type[T], primary_key: Any) -> bool:
        """
        Delete a record from the database.
        
        Args:
            cls: The dataclass type
            primary_key: The primary key value of the record to delete
            
        Returns:
            True if the record was deleted, False if it didn't exist
        """
        table_name = self._get_table_name(cls)
        
        if table_name not in self._tables:
            return False
        
        if primary_key in self._tables[table_name]:
            del self._tables[table_name][primary_key]
            return True
        
        return False
    
    def get(self, cls: Type[T], primary_key: Any) -> Optional[T]:
        """
        Get a record from the database by primary key.
        
        Args:
            cls: The dataclass type
            primary_key: The primary key value
            
        Returns:
            The dataclass instance if found, None otherwise
        """
        table_name = self._get_table_name(cls)
        
        if table_name not in self._tables:
            return None
        
        if primary_key not in self._tables[table_name]:
            return None
        
        # Convert dictionary back to dataclass instance with proper type conversion
        data = self._tables[table_name][primary_key]
        return self._convert_from_json(data, cls)
    
    def get_all(self, cls: Type[T], predicate: Optional[Callable[[T], bool]] = None) -> List[T]:
        """
        Get all records of a specific type from the database.
        
        Args:
            cls: The dataclass type
            predicate: Optional filter function
            
        Returns:
            List of dataclass instances
        """
        table_name = self._get_table_name(cls)
        
        if table_name not in self._tables:
            return []
        
        # Convert all dictionaries back to dataclass instances with proper type conversion
        results = []
        for data in self._tables[table_name].values():
            obj = self._convert_from_json(data, cls)
            if predicate is None or predicate(obj):
                results.append(obj)
        
        return results
    
    def save(self, filename: Union[str, Path]):
        """
        Save the entire database to a JSON file.
        
        Args:
            filename: Path to the JSON file to save to
        """
        filepath = Path(filename)
        
        # Create directory if it doesn't exist
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        # Prepare data for JSON serialization
        data_to_save = {
            "tables": self._tables,
            "primary_keys": self._primary_keys,
            "dataclass_names": {table: cls.__module__ + "." + cls.__qualname__ 
                               for table, cls in self._dataclass_registry.items()}
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data_to_save, f, indent=2, ensure_ascii=False)
    
    def load(self, filename: Union[str, Path], dataclasses: Dict[str, Type]):
        """
        Load a database from a JSON file.
        
        Args:
            filename: Path to the JSON file to load from
            dataclasses: Dictionary mapping table names to dataclass types
        """
        filepath = Path(filename)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Database file '{filepath}' does not exist")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Restore the database state
        loaded_tables = data.get("tables", {})
        self._primary_keys = data.get("primary_keys", {})
        
        # Clear current state
        self._tables.clear()
        
        # Register the provided dataclasses and reconstruct tables
        for table_name, cls in dataclasses.items():
            # Validate the dataclass before registering
            self._validate_dataclass_fields(cls)
            
            self._dataclass_registry[table_name] = cls
            if table_name not in self._primary_keys:
                self._primary_keys[table_name] = self._get_primary_key_field(cls)
            
            # Initialize table
            self._tables[table_name] = {}
            
            # Load data if it exists in the saved file
            if table_name in loaded_tables:
                table_data = loaded_tables[table_name]
                
                # Get the primary key field info to handle type conversion
                primary_key_field = self._primary_keys[table_name]
                dataclass_fields = fields(cls)
                primary_key_type = None
                
                for field in dataclass_fields:
                    if field.name == primary_key_field:
                        primary_key_type = field.type
                        break
                
                # Reconstruct the table with proper primary key types
                for pk_str, record_data in table_data.items():
                    # Convert primary key back to original type
                    if primary_key_type == int:
                        pk_value = int(pk_str)
                    elif primary_key_type == float:
                        pk_value = float(pk_str)
                    else:
                        pk_value = pk_str
                    
                    self._tables[table_name][pk_value] = record_data
    
    def load(self, filename: Union[str, Path]):
        """
        Load a database from a JSON file with automatic dataclass discovery.
        
        This method automatically discovers dataclasses in the caller's scope
        that match the table names in the JSON file.
        
        Args:
            filename: Path to the JSON file to load from
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If required dataclasses cannot be found in scope
        """
        filepath = Path(filename)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Database file '{filepath}' does not exist")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Get table names from the saved file
        table_names = list(data.get("tables", {}).keys())
        
        # Automatically discover dataclasses
        caller_frame = inspect.currentframe().f_back
        discovered_dataclasses = self._discover_dataclasses(table_names, caller_frame)
        
        # Use the manual load method
        self.load_with_dataclasses(filename, discovered_dataclasses)
    
    def load_with_dataclasses(self, filename: Union[str, Path], dataclasses: Dict[str, Type]):
        """
        Load a database from a JSON file with explicitly provided dataclasses.
        
        This method allows manual specification of dataclasses, useful when
        automatic discovery doesn't work or for more control.
        
        Args:
            filename: Path to the JSON file to load from
            dataclasses: Dictionary mapping table names to dataclass types
        """
        filepath = Path(filename)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Database file '{filepath}' does not exist")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Restore the database state
        loaded_tables = data.get("tables", {})
        self._primary_keys = data.get("primary_keys", {})
        
        # Clear current state
        self._tables.clear()
        
        # Register the provided dataclasses and reconstruct tables
        for table_name, cls in dataclasses.items():
            # Validate the dataclass before registering
            self._validate_dataclass_fields(cls)
            
            self._dataclass_registry[table_name] = cls
            if table_name not in self._primary_keys:
                self._primary_keys[table_name] = self._get_primary_key_field(cls)
            
            # Initialize table
            self._tables[table_name] = {}
            
            # Load data if it exists in the saved file
            if table_name in loaded_tables:
                table_data = loaded_tables[table_name]
                
                # Get the primary key field info to handle type conversion
                primary_key_field = self._primary_keys[table_name]
                dataclass_fields = fields(cls)
                primary_key_type = None
                
                for field in dataclass_fields:
                    if field.name == primary_key_field:
                        primary_key_type = field.type
                        break
                
                # Reconstruct the table with proper primary key types
                for pk_str, record_data in table_data.items():
                    # Convert primary key back to original type
                    if primary_key_type == int:
                        pk_value = int(pk_str)
                    elif primary_key_type == float:
                        pk_value = float(pk_str)
                    else:
                        pk_value = pk_str
                    
                    self._tables[table_name][pk_value] = record_data
    
    def clear(self):
        """Clear all data from the database."""
        self._tables.clear()
        self._primary_keys.clear()
        self._dataclass_registry.clear()
