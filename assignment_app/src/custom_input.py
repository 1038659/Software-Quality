import re

original_input = input

def input(prompt="", validation_func=None):
    while True:
        user_input = original_input(prompt)
        
        # Sanitize input
        user_input = re.sub(r"[;'\"]", "", user_input)
        
        # Validate length
        if len(user_input) > 30:
            print("Input cannot be longer than 30 characters. Please try again.")
            continue
        
        # Validate non-null input
        if not user_input:
            print("Input cannot be null or empty. Please try again.")
            continue
        
        if validation_func:
            try:
                validation_func(user_input)
            except ValueError as e:
                print(f"Validation error: {e}. Please try again.")
                continue
        
        return user_input

# Example usage:
# def validate_length(user_input):
#     if len(user_input) < 5:
#         raise ValueError("Input must be at least 5 characters long")
# user_input = input("Enter something: ", validation_func=validate_length)
