import src.bank as bank

def test1_base_scenario():
    bank_system = bank.Bank()

    client1 = bank.Client("Mikhail", "Kapital", None, "Verified", 777, 44, "NomerokBlatnoi")

    client1_id = bank_system.add_client(client1)
    bank_system.open_account(client1_id, "Saving", "RUB")
    bank_system.open_account(client1_id, "Premium", "RUB")

    client1_id2 = bank_system.authenticate_client(777, "NomerokBlatnoi")
    if client1_id is not client1_id2:
        print(f"ID client 1 is not match: {client1_id} and {client1_id2}")

def test2_freeze_account():
    bank_system = bank.Bank()

    client1 = bank.Client("Mikhail", "Kapital", None, "Verified", 777, 44, "NomerokBlatnoi")

    client1_id = bank_system.add_client(client1)
    account1_id = bank_system.open_account(client1_id, "Saving", "RUB")
    account2_id = bank_system.open_account(client1_id, "Premium", "RUB")

    account2 = bank_system.get_account(client1_id, "Premium", account2_id)
    account1 = bank_system.get_account(client1_id, "Saving", account1_id)

    bank_system.freeze_account(client1_id, "Premium", account2_id)

    try:
        account1.deposit(1000)
    except Exception as e:
        print(f"We have non expected error: {e}")

    try:
        account2.deposit(1000)
    except Exception as e:
        print(f"We have expected error: {e}")


    client1_id2 = bank_system.authenticate_client(777, "NomerokBlatnoi")
    if client1_id is not client1_id2:
        print(f"ID client 1 is not match: {client1_id} and {client1_id2}")

def test3_blocked_account():
    bank_system = bank.Bank()

    client1 = bank.Client("Mikhail", "Kapital", None, "Verified", 777, 44, "NomerokBlatnoi")

    client1_id = bank_system.add_client(client1)



    try:
        bank_system.authenticate_client(777, "NomerokBlatnoi111")
    except ValueError as e:
        print(f"We have expected error: {e}")

    bank_system.open_account(client1_id, "Saving", "RUB")

    try:
       bank_system.authenticate_client(777, "NomerokBlatnoi222")
    except ValueError as e:
        print(f"We have expected error: {e}")

    bank_system.open_account(client1_id, "Premium", "RUB")

    try:
        bank_system.authenticate_client(777, "NomerokBlatnoi333")
    except ValueError as e:
        print(f"We have expected error: {e}")

    bank_system.open_account(client1_id, "Investment", "RUB")

def run():
    print("\n\n\nTESTS DAY 3")

    try:
        test1_base_scenario()
        print("All is okay with saving account account (Excepted)")
    except Exception as e:
        print("We didn't expect this error, we need to fix that: ", e)

    try:
        test2_freeze_account()
        print("All is okay with freeze (Expected)")
    except Exception as e:
        print("We didn't expect this error, we need to fix that: ", e)

    try:
        test3_blocked_account()
        print("All is okay with freeze (Expected)")
    except Exception as e:
        print("We have expected error, blocked account: ", e)

