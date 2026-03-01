from src.models import BankAccount
import uuid
from src.exceptions import AccountFrozenError

def test1_frozen_account():
    frozen_account = BankAccount("", "John", "Doe", 120.0, "Frozen", "RUB")

    frozen_account.deposit(120_000)
    frozen_account.withdraw(10)

def test1_active_account():
    active_account = BankAccount(uuid.uuid4(), "Maria", "Sharapova", 120_000.0, "Active", "EUR")

    active_account.deposit(120_000.0)
    active_account.withdraw(10)

def run():
    print("\n\n\nTESTS DAY 1")

    try:
        test1_active_account()
        print("All is okay with active account")
    except Exception as e:
        print("We didn't expect this error, we need to fix that: ", e)



    try:
        test1_frozen_account()
        print("All is okay with Frozen account. (Unexpected)")
    except AccountFrozenError as e:
        print("We expected this action. We except the error: ", e)