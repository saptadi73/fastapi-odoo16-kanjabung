from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class BalanceSheetRequest(BaseModel):
    company_id: int
    date_from: Optional[str] = None
    date_to: Optional[str] = None


class BalanceSheetFilters(BaseModel):
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    company_id: int
    company_name: Optional[str] = None
    analytic_account_ids: List[int] = []

class BalanceSheetFilterCombined(BaseModel):
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    company_id: int
    analytic_account_id: int

class CompanyRequest(BaseModel):
    company_id: int


class BalanceSheetAccountLine(BaseModel):
    id: int
    code: Optional[str] = None
    name: Optional[str] = None
    type: Optional[str] = None
    balance: float
    debit: float
    credit: float
    company_id: Optional[int] = None
    company_name: Optional[str] = None


class BalanceSheetLines(BaseModel):
    assets: List[BalanceSheetAccountLine] = []
    liabilities: List[BalanceSheetAccountLine] = []
    equity: List[BalanceSheetAccountLine] = []


class ReportLine(BaseModel):
    id: int
    date: str
    account_id: int
    account_name: Optional[str] = None
    account_code: Optional[str] = None
    debit: float
    credit: float
    balance: float
    analytic_distribution: Dict[str, Any] = {}
    company_id: Optional[int] = None
    company_name: Optional[str] = None


class BalanceSheetSummary(BaseModel):
    total_assets: float
    total_liabilities: float
    total_equity: float
    total_liabilities_equity: float
    balanced: bool
    difference: float


class BalanceSheetCompany(BaseModel):
    id: int
    name: str
    currency: Optional[str] = None
    currency_symbol: Optional[str] = None


class BalanceSheetResponse(BaseModel):
    status: str
    filters: BalanceSheetFilters
    balance_sheet_lines: BalanceSheetLines
    report_lines: List[ReportLine]
    summary: BalanceSheetSummary
    company: BalanceSheetCompany

    class Config:
        from_attributes = True


# Models for Combined Analytic Report

class TransactionLine(BaseModel):
    date: str
    move_name: str
    account_code: str
    account_name: str
    label: str
    partner: Optional[str] = None
    analytic_distribution: Dict[str, Any] = {}
    debit: float
    credit: float
    balance: float


class AccountDetail(BaseModel):
    account_id: int
    account_code: str
    account_name: str
    account_type: str
    opening_debit: float
    opening_credit: float
    opening_balance: float
    opening_transactions: List[TransactionLine] = []
    opening_transaction_count: int
    period_debit: float
    period_credit: float
    period_balance: float
    period_transactions: List[TransactionLine] = []
    period_transaction_count: int
    ending_debit: float
    ending_credit: float
    ending_balance: float


class AccountGroupDetail(BaseModel):
    group_id: int
    group_name: str
    group_code: str
    opening_debit: float
    opening_credit: float
    opening_balance: float
    period_debit: float
    period_credit: float
    period_balance: float
    ending_debit: float
    ending_credit: float
    ending_balance: float
    accounts: List[AccountDetail] = []


class SectionGrandTotal(BaseModel):
    opening_balance: float
    period_balance: float
    ending_balance: float


class BalanceSheetSection(BaseModel):
    groups: List[AccountGroupDetail] = []
    grand_total: SectionGrandTotal


class IncomeExpenseSection(BaseModel):
    groups: List[AccountGroupDetail] = []
    total_debit: float
    total_credit: float
    net: float


class ProfitLoss(BaseModel):
    net_profit: float
    is_profit: bool


class OpeningSummary(BaseModel):
    assets: float
    liabilities: float
    equity: float


class PeriodSummary(BaseModel):
    assets: float
    liabilities: float
    equity: float
    income_net: float
    expense_net: float
    net_profit: float


class EndingSummary(BaseModel):
    assets: float
    liabilities: float
    equity: float
    liabilities_equity_plus_pl: float
    balanced: bool
    difference: float


class CombinedSummary(BaseModel):
    opening: OpeningSummary
    period: PeriodSummary
    ending: EndingSummary


class AnalyticFilters(BaseModel):
    date_from: str
    date_to: str
    analytic_account_id: int
    analytic_account_name: str


class CombinedAnalyticResponse(BaseModel):
    status: str
    company: BalanceSheetCompany
    filters: AnalyticFilters
    assets: BalanceSheetSection
    liabilities: BalanceSheetSection
    equity: BalanceSheetSection
    income: IncomeExpenseSection
    expense: IncomeExpenseSection
    profit_loss: ProfitLoss
    summary: CombinedSummary

    class Config:
        from_attributes = True
