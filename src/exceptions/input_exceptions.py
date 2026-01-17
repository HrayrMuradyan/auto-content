class InvalidInputError(Exception):
    def __init__(self, variable_name, value, expected_type):
        self.variable_name = variable_name
        self.value = value
        self.expected_type = expected_type
        message = (
            f"Invalid input for '{variable_name}': "
            f"got {type(value).__name__}, expected {expected_type.__name__}"
        )
        super().__init__(message)