from typing import Literal, Optional, get_args
from uuid import uuid4, UUID
import src.exceptions as exceptions
import time as tm
from datetime import datetime, time

allowed_status = Literal["Active", "Frozen", "Closed"]
allowed_currency = Literal["RUB", "USD", "EUR", "KZT", "CNY"]

class AbstractAccount:
    def __init__(self, account_id, name: str, surname: str, balance: float, status: Literal["Active", "Frozen", "Closed"]):
        self.ID = account_id
        self.Name: str = name
        self.Surname: str = surname
        self._balance: float = balance
        self.Status: Literal["Active", "Frozen", "Closed"] = status

    def deposit(self, amount: float):
        self._balance += amount

    def withdraw(self, amount: float):
        self._balance -= amount

    def get_account_info(self):
        print(f"Account_id: {self.ID}\nOwner Name: {self.Name} {self.Surname}\nBalance: {self._balance}\nStatus: {self.Status}")

class BankAccount(AbstractAccount):
    def __init__(self, account_id: Optional[UUID], name: str, surname: str, balance: float, status: Literal["Active", "Frozen", "Closed"], currency: Literal["RUB", "USD", "EUR", "KZT", "CNY"]):

        try:
            name, surname, balance, status, currency =  self.validate_data(name, surname, balance, status, currency)
        except ValueError as e:
            print(f"Error validate data: {e}")

        super().__init__(self.validate_id(account_id), name, surname, balance, status)

        self.currency = currency
        self.LastWithdrawTime = None
        self.WithdrawQuantitiesAtLimit = 0

    def __str__(self) -> str:
        return f"Account Type: {type(self)}\nClient Name::Surname: {self.Name}::{self.Surname}\nID: {self.ID.hex[-4:]}\nStatus: {self.Status}\nBalance: {self._balance} {self.currency}"

    def validate_id(self, account_id) -> UUID:
        if not isinstance(account_id, UUID) or account_id is None:
            return uuid4()
        return account_id

    def validate_operation_time(self) -> bool:
        now = datetime.now().time()

        return time(0, 0) <= now <= time(5, 00)

    def validate_data(self, name, surname, balance, status, currency) -> Optional[tuple[str, str, float, str, str]]:
        if not isinstance(name, str) or len(name) < 2:
            raise ValueError("Name should have more than two chars and should be str typ")

        if not isinstance(surname, str) or len(name) < 2:
            raise ValueError("Surname should have more than two chars and should be str type")

        if not isinstance(balance, float) or balance < 0:
            raise ValueError("Balance should be float type and doesn't have nonplus value")

        allowed = get_args(allowed_status)
        if status not in allowed:
            raise ValueError(f"Incorrect status: {status}\n Use one of this: {allowed}")

        allowed = get_args(allowed_currency)
        if currency not in allowed:
            raise ValueError(f"Incorrect status: {currency}\n Use one of this: {allowed}")

        return name, surname, balance, status, currency

    def deposit(self, amount: float):
        if self.validate_operation_time():
            raise exceptions.BlockedOperationTime

        self.validate_operations(amount, False)

        super().deposit(amount)

    def withdraw(self, amount: float):
        if self.validate_operation_time():
            raise exceptions.BlockedOperationTime

        self.fraud_suspicious_activities()
        self.validate_operations(amount, True)

        super().withdraw(amount)

    def fraud_suspicious_activities(self):
        if self.LastWithdrawTime is None:
            self.LastWithdrawTime = tm.monotonic()
            self.WithdrawQuantitiesAtLimit = 1
            return

        if (tm.monotonic() - self.LastWithdrawTime) >= 600:
            self.WithdrawQuantitiesAtLimit = 0
            self.LastWithdrawTime = None
        else:
            self.WithdrawQuantitiesAtLimit += 1
            if self.WithdrawQuantitiesAtLimit >= 10:
                print("We have a suspicious activities")
            else:
                self.LastWithdrawTime = tm.monotonic()




    def _non_negative_balance(self, amount):
        if self._balance - amount < 0:
            raise exceptions.InsufficientFundsError

    def validate_operations(self, amount: float, withdraw: bool):
        if self.Status in "Frozen":
            raise exceptions.AccountFrozenError
        elif self.Status in "Closed":
            raise exceptions.AccountClosedError
        if amount < 0:
            raise exceptions.InvalidOperationError

        if withdraw:
            self._non_negative_balance(amount)


    def get_account_info(self):
        super().get_account_info()
        print("Currency: ", self.currency)


class SavingAccount(BankAccount):
    def __init__(self, account_id: Optional[UUID], name: str, surname: str, balance: float, status: Literal["Active", "Frozen", "Closed"], currency: Literal["RUB", "USD", "EUR", "KZT", "CNY"], min_balance: float, monthly_interest: int):
        super().__init__(account_id, name, surname, balance, status, currency)
        self.MinBalance = min_balance
        self.MonthlyInterest = monthly_interest
        self.Limit = 1_000_000

    def __str__(self) -> str:
        return super().__str__() + f"\nMinimal balance: {self.MinBalance}\nMonthly interest: {self.MonthlyInterest}\nLimit: {self.Limit}"

    def withdraw(self, amount: float):
        self.validate_operations(amount, True)

        super().withdraw(amount)

    def validate_operations(self, amount: float, withdraw: bool):
        if withdraw and self._balance - amount < self.MinBalance:
            raise exceptions.InsufficientFundsError("It`s a saving account and you need to have a minimal account balance")
        if amount > self.Limit:
            raise exceptions.OperationLimitError(self.Limit)

        super().validate_operations(amount, withdraw)

    def apply_monthly_interest(self):
        self._balance = (self._balance * (self.MonthlyInterest / 100) ) + self._balance

    def get_account_info(self):
        super().get_account_info()
        print(f"Minimal Balance: {self.MinBalance}\nMonthly Interest: {self.MonthlyInterest}\nLimit: {self.Limit}")


class PremiumAccount(BankAccount):
    def __init__(self, account_id: Optional[UUID], name: str, surname: str, balance: float, status: Literal["Active", "Frozen", "Closed"], currency: Literal["RUB", "USD", "EUR", "KZT", "CNY"], fixed_commission: float, overdraft_value: float):
        super().__init__(account_id, name, surname, balance, status, currency)
        self.Limit = 5_000_000
        self.OverdraftValue = overdraft_value
        self.FixedCommission = fixed_commission


    def __str__(self) -> str:
        return super().__str__() + f"\nLimit: {self.Limit}\nOverdraftValue: {self.OverdraftValue}\nFixed Commission: {self.FixedCommission}"

    def withdraw(self, amount: float):
        super().withdraw(amount + self.FixedCommission)

    def validate_operations(self, amount: float, withdraw: bool):
        if amount > self.Limit:
            raise exceptions.OperationLimitError(self.Limit)

        super().validate_operations(amount, withdraw)

    def _non_negative_balance(self, amount):
        result_balance = (self._balance + self.OverdraftValue) - amount
        if  result_balance < 0:
            raise exceptions.InsufficientFundsError(f"You exceeded overdraft limit: {result_balance}")

    def get_account_info(self):
        super().get_account_info()
        print(f"Limit: {self.Limit}\nOverdraft Value: {self.OverdraftValue}\nFixed Commission: {self.FixedCommission}")

class InvestmentAccount(BankAccount):
    def __init__(self, account_id: Optional[UUID], name: str, surname: str, balance: float, status: Literal["Active", "Frozen", "Closed"], currency: Literal["RUB", "USD", "EUR", "KZT", "CNY"], year_interest_rate: int):
        super().__init__(account_id, name, surname, balance, status, currency)
        self.Limit = 1_000_000
        self.Portfolio = {
            "stocks": {
                "AAPL": {"qty": 10, "price": 180.0},
                "MSFT": {"qty": 5,  "price": 420.0},},
            "bonds": {
                "US10Y": {"qty": 2, "price": 1000.0},
            },
            "etf": {
                "SPY": {"qty": 3, "price": 450.0},
            },
        }
        self.YearInterestRate = year_interest_rate

    def __str__(self) -> str:
        return super().__str__() + f"Portfolio: {self.Portfolio}\nYear Interest Rate: {self.YearInterestRate}\nLimit: {self.Limit}"

    def withdraw(self, amount: float):
        self.validate_operations(amount, True)

        super().withdraw(amount)

    def validate_operations(self, amount: float, withdraw: bool):
        if amount > self.Limit:
            raise exceptions.OperationLimitError(self.Limit)

        super().validate_operations(amount, withdraw)

    def project_yearly_growth(self, active_name: str) -> float:
        if not active_name in self.Portfolio:
            raise ValueError("Invalid active name")

        full_cost = self.active_full_cost(active_name)

        return full_cost + (full_cost * (self.YearInterestRate / 100))

    def active_full_cost(self, active_name: str) -> float:
        full_cost = 0
        for active in self.Portfolio[active_name].values():
            full_cost += (active["qty"] + active["price"])

        return full_cost

    def get_account_info(self):
        super().get_account_info()
        print(f"Portfolio: {self.Portfolio}\nYear Interest Rate: {self.YearInterestRate}\nLimit: {self.Limit}")