import src.models as models
import src.exceptions as excepts

def test1_saving_account():
    saving_account = models.SavingAccount("", "Rick", "James", 1200.0, "Active", "RUB", 1000.0, 10)

    print("\t\t__str__\n", saving_account)

    saving_account.deposit(120_000)

    saving_account.withdraw(1000) # нормальное поведение

    print("\t\tget_account_info")
    saving_account.get_account_info()

    saving_account.apply_monthly_interest()

    print("\t\t__str__\n", saving_account)

    saving_account.withdraw(132_000) # выходим за рамки минимального баланса

def test2_premium_account():
    premium_account = models.PremiumAccount("", "Flex", "Iboi", 1200.0, "Active", "EUR", 200, 20_000)

    print("\t\t__str__\n", premium_account)

    premium_account.deposit(120_000)

    premium_account.withdraw(1000) # нормальное поведение

    print("\t\tget_account_info")
    premium_account.get_account_info()

    print("\t\t__str__\n", premium_account)

    premium_account.withdraw(139_000) # нормальное поведение: выходим за рамки минимального баланса

    print("\t\t__str__\n", premium_account) # фиксировванная коммиссия за каждое снятие с Premium счёта

def test3_invest_account():
    invest_account = models.InvestmentAccount("", "Dan", "Ben", 1200.0, "Active", "USD", 200)

    print("\t\t__str__\n", invest_account)

    invest_account.deposit(120_000)

    invest_account.withdraw(1000)

    stocks_growth = invest_account.project_yearly_growth("stocks")
    etf_growth = invest_account.project_yearly_growth("etf")
    bonds_growth = invest_account.project_yearly_growth("bonds")

    print(f"\tproject yearly growth\nStocks: {stocks_growth}\nETF: {etf_growth}\nBonds: {bonds_growth}")


def run():
    print("\n\n\nTESTS DAY 2")

    try:
        test1_saving_account()
        print("All is okay with saving account account (Unexpected)")
    except excepts.InsufficientFundsError as e:
        print("We expected this action. We except the error: ", e)

    try:
        test2_premium_account()
        print("All is okay with premium account (Expected)")
    except Exception as e:
        print("We didn't expect this error, we need to fix that: ", e)

    try:
        test3_invest_account()
        print("All is okay with invest account (Expected)")
    except Exception as e:
        print("We didn't expect this error, we need to fix that: ", e)
