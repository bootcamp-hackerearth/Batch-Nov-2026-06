import json

def load_name_list(file_path):
    """Load the name list from a JSON file."""
    try:
        with open(file_path, 'r') as file:
            name_list = json.load(file)
        return name_list
    except FileNotFoundError:
        print(f"Error: The file {file_path} was not found.")
        return []
    except json.JSONDecodeError:
        print(f"Error: The file {file_path} is not a valid JSON file.")
        return []

