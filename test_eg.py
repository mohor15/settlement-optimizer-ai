from src.data.schemas import Trade

trade = Trade(
    trade_id="T0001",
    asset="AAPL",
    asset_type="Equity",
    trade_type="BUY",
    currency="USD",
    amount=12_500_000,
    deadline=120,
    priority="HIGH",
    penalty=25000,
    counterparty="Goldman Sachs",
    custodian="Euroclear",
)

print(trade)