
class AccountFrozenError(Exception):
    def __init__(self):
        super().__init__("You can't do operations with your account, because it is Frozen")

class AccountClosedError(Exception):
    def __init__(self):
        super().__init__("Your account is closed, if you need to work with our bank make new account!")

class InvalidOperationError(Exception):
    def __init__(self):
        super().__init__("Operations: () is not valid")

class InsufficientFundsError(Exception):
    def __init__(self, msg: str = "You didn't have enough money, bro"):
        super().__init__(msg)

class OperationLimitError(Exception):
    def __init__(self, amount: int):
        super().__init__(f"You didnt`t get more than {amount} at one operation")

class ClientBlocked(Exception):
    def __init__(self, client_id: str):
        super().__init__(f"Your account is blocked: {client_id}")

class BlockedOperationTime(Exception):
    def __init__(self):
        super().__init__("From 00:00 to 05:00")