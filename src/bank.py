from uuid import uuid4, UUID
from typing import Literal, Optional, Union
from src.models import PremiumAccount, SavingAccount, InvestmentAccount
import hashlib
from src.exceptions import ClientBlocked
import time

class Client:
    def __init__(self, name: str, surname: str, client_id: UUID, status: Literal["Verified", "Pending", "Blocked"], phone_number: int, age: int, password: str):
        self.ID = self.validate_id(client_id)
        self.Name = name
        self.Surname = surname
        self.Status = status
        self.PhoneNumber = phone_number
        self.PasswordHash = hashlib.sha256(password.encode("utf-8")).hexdigest()
        self.Accounts = {}

        self.LastFailedAttempt = None
        self.FailedEnterAttempts = 0
        self.IsBlocked = False

        self.validate_age(age)
        self.Age = age

    def validate_id(self, client_id: UUID):
        if client_id == None:
            return uuid4()
        return client_id

    def validate_age(self, age: int):
        if age < 18:
            raise ValueError("The age under the 18")

account_types = {"Saving", "Premium", "Investment"}

class Bank:
    def __init__(self):
        self.ClientList = {}
        self.AuthenticateList = {}


    def add_client(self, client: Client) -> str:
        self.ClientList[client.ID.hex] = client
        self.AuthenticateList[client.PhoneNumber] = (client.PasswordHash, client.ID.hex)
        return client.ID.hex

    def open_account(self, client_id: str, account_type: Literal["Saving", "Premium", "Investment"], currency: Literal["RUB", "USD", "EUR", "KZT", "CNY"]) -> str:
        if self.ClientList[client_id].IsBlocked:
            raise ClientBlocked(client_id)

        self.validate_account_type(account_type, account_types)
        client = self.ClientList[client_id]

        account_id = uuid4()

        if account_type is "Saving":
            client.Accounts[account_type] = SavingAccount(account_id, client.Name, client.Surname, 0.0, "Active", currency,
                                                 10_000, 15)
        elif account_type is "Premium":
            client.Accounts[account_type] = PremiumAccount(account_id, client.Name, client.Surname, 0.0, "Active", currency,
                                                 200, 20_000)
        elif account_type is "Investment":
            client.Accounts[account_type] = InvestmentAccount(account_id, client.Name, client.Surname, 0.0, "Active", currency,
                                                  18)
        return account_id.hex

    def validate_account_type(self, account_type, allowed_types):
        if account_type not in allowed_types:
            raise ValueError("Invalid account type, please try again.")

    def close_account(self, client_id: str, account_type: Literal["Saving", "Premium", "Investment"], account_id: str):
        if self.ClientList[client_id].IsBlocked:
            raise ClientBlocked(client_id)

        self.validate_account_type(account_type, account_types)
        client = self.ClientList[client_id]

        if client.Accounts[account_type].ID is account_id:
            client.Accounts.pop(account_type, None)
        else:
            raise ValueError(f"We didn't close account. Invalid account_id: {account_id}")

    def freeze_account(self, client_id: str, account_type: Literal["Saving", "Premium", "Investment"], account_id: str):
        if self.ClientList[client_id].IsBlocked:
            raise ClientBlocked(client_id)

        self.validate_account_type(account_type, account_types)
        client = self.ClientList[client_id]

        if client.Accounts[account_type].ID.hex == account_id:
            client.Accounts[account_type].Status = "Frozen"
        else:
            raise ValueError(f"We didn't freeze account. Invalid account_id: {account_id}")

    def get_account(self, client_id: str, account_type: Literal["Saving", "Premium", "Investment"], account_id: str) -> Union[PremiumAccount, SavingAccount, InvestmentAccount, None]:
        if self.ClientList[client_id].IsBlocked:
            raise ClientBlocked(client_id)

        self.validate_account_type(account_type, account_types)
        client = self.ClientList[client_id]

        if client.Accounts[account_type].ID.hex == account_id:
            return client.Accounts[account_type]
        else:
            raise ValueError(f"We didn't return account. Invalid account_id: {account_id}")

    def unfreeze_account(self, client_id: str, account_type: Literal["Saving", "Premium", "Investment"], account_id: str):
        if self.ClientList[client_id].IsBlocked:
            raise ClientBlocked(client_id)

        self.validate_account_type(account_type, account_types)
        client = self.ClientList[client_id]

        if client.Accounts[account_type].ID is account_id:
            client.Accounts[account_type].Status = "Active"
        else:
            raise ValueError(f"We didn't unfreeze account. Invalid account_id: {account_id}")

    def authenticate_client(self, phone_number: int, password: str) -> Optional[str]:
        password_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
        if phone_number in self.AuthenticateList:
            client_id = self.AuthenticateList[phone_number][1]
            if self.ClientList[client_id].IsBlocked:
                raise ClientBlocked(client_id)

            if password_hash in self.AuthenticateList[phone_number][0]:
                return  self.AuthenticateList[phone_number][1]
            else:
                self.attempts_antifraud(client_id)
                raise ValueError("Incorrect password")
        else:
            raise ValueError("Invalid phone number")

    def attempts_antifraud(self, client_id: str):
        client = self.ClientList[client_id]

        if client.LastFailedAttempt is None:
            client.LastFailedAttempt = time.monotonic()
            client.FailedEnterAttempts = 1
            return

        if time.monotonic() - client.LastFailedAttempt >= 3600:
            client.LastFailedAttempt = None
            client.FailedEnterAttempts = 0
        else:
            client.FailedEnterAttempts += 1
            if client.FailedEnterAttempts >= 3:
                self.ClientList[client_id].IsBlocked = True
            else:
                client.LastFailedAttempt = time.monotonic()

    def search_accounts(self, account_type: Literal["Saving", "Premium", "Investment"]):
        self.validate_account_type(account_type, account_types)
        accounts = []
        for client in self.ClientList:
            if account_type in client.Accounts:
                accounts.append(client.Accounts[account_type])

        return accounts