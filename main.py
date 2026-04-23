from models.portfolio import Portfolio
from ui.dashboard import run_dashboard


def main():
    portfolio = Portfolio()
    run_dashboard(portfolio)


if __name__ == "__main__":
    main()
