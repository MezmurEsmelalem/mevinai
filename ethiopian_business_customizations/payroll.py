import frappe
from frappe.utils import flt, nowdate

from ethiopian_business_customizations.constants import (
	BASIC_ABBR,
	BASIC_COMPONENT,
	BASIC_SALARY_ACCOUNT_FIELD,
	EMPLOYEE_PENSION_ABBR,
	EMPLOYEE_PENSION_COMPONENT,
	EMPLOYEE_PENSION_PAYABLE_ACCOUNT_FIELD,
	EMPLOYEE_PENSION_RATE,
	EMPLOYER_PENSION_ABBR,
	EMPLOYER_PENSION_AMOUNT_FIELD,
	EMPLOYER_PENSION_COMPONENT,
	EMPLOYER_PENSION_EXPENSE_ACCOUNT_FIELD,
	EMPLOYER_PENSION_JV_FIELD,
	EMPLOYER_PENSION_PAYABLE_ACCOUNT_FIELD,
	EMPLOYER_PENSION_RATE,
	INCOME_TAX_ABBR,
	INCOME_TAX_COMPONENT,
	INCOME_TAX_PAYABLE_ACCOUNT_FIELD,
	PAYE_SLAB_PREFIX,
	SALARY_STRUCTURE_PREFIX,
)

PAYE_BANDS = (
	(0, 2000, 0),
	(2000, 4000, 15, 300),
	(4000, 7000, 20, 500),
	(7000, 10000, 25, 850),
	(10000, 14000, 30, 1350),
	(14000, 0, 35, 2050),
)

ANNUAL_SLABS = (
	(0, 24000, 0),
	(24001, 48000, 15),
	(48001, 84000, 20),
	(84001, 120000, 25),
	(120001, 168000, 30),
	(168001, 0, 35),
)


def calculate_paye(monthly_taxable_income):
	income = max(flt(monthly_taxable_income), 0)
	for band in PAYE_BANDS:
		lower, upper = band[0], band[1]
		if upper and income > upper:
			continue
		if income <= lower:
			return 0
		return income * band[2] / 100 - (band[3] if len(band) > 3 else 0)
	return 0


def calculate_net_pay(gross_pay, employee_pension, paye, loan_repayment=0):
	return flt(gross_pay) - flt(employee_pension) - flt(paye) - flt(loan_repayment)


def setup_payroll():
	for company in frappe.get_all("Company", pluck="name"):
		setup_salary_components(company)
		create_income_tax_slab(company)
		create_salary_structure(company)


def setup_salary_components(company):
	component_definitions = (
		{
			"name": BASIC_COMPONENT,
			"abbr": BASIC_ABBR,
			"type": "Earning",
			"formula": "base",
			"amount_based_on_formula": 1,
			"depends_on_payment_days": 1,
			"is_tax_applicable": 1,
			"account_field": BASIC_SALARY_ACCOUNT_FIELD,
		},
		{
			"name": EMPLOYEE_PENSION_COMPONENT,
			"abbr": EMPLOYEE_PENSION_ABBR,
			"type": "Deduction",
			"formula": f"base * {EMPLOYEE_PENSION_RATE} / 100.0",
			"amount_based_on_formula": 1,
			"depends_on_payment_days": 1,
			"is_tax_applicable": 0,
			"is_income_tax_component": 0,
			"exempted_from_income_tax": 0,
			"account_field": EMPLOYEE_PENSION_PAYABLE_ACCOUNT_FIELD,
		},
		{
			"name": INCOME_TAX_COMPONENT,
			"abbr": INCOME_TAX_ABBR,
			"type": "Deduction",
			"depends_on_payment_days": 0,
			"variable_based_on_taxable_salary": 1,
			"is_income_tax_component": 1,
			"exempted_from_income_tax": 0,
			"account_field": INCOME_TAX_PAYABLE_ACCOUNT_FIELD,
		},
		{
			"name": EMPLOYER_PENSION_COMPONENT,
			"abbr": EMPLOYER_PENSION_ABBR,
			"type": "Deduction",
			"formula": f"base * {EMPLOYER_PENSION_RATE} / 100.0",
			"amount_based_on_formula": 1,
			"depends_on_payment_days": 0,
			"statistical_component": 1,
			"do_not_include_in_total": 1,
			"do_not_include_in_accounts": 1,
			"is_income_tax_component": 0,
			"exempted_from_income_tax": 0,
		},
	)

	for definition in component_definitions:
		component = get_or_create_salary_component(definition)
		account_field = definition.get("account_field")
		account = frappe.get_cached_value("Company", company, account_field) if account_field else None
		if account and not any(row.company == company for row in component.accounts):
			component.append("accounts", {"company": company, "account": account})
			component.save(ignore_permissions=True)


def get_or_create_salary_component(definition):
	name = definition["name"]
	if frappe.db.exists("Salary Component", name):
		component = frappe.get_doc("Salary Component", name)
	else:
		component = frappe.new_doc("Salary Component")
		component.salary_component = name

	for field in (
		"salary_component_abbr",
		"type",
		"formula",
		"amount_based_on_formula",
		"depends_on_payment_days",
		"is_tax_applicable",
		"variable_based_on_taxable_salary",
		"is_income_tax_component",
		"exempted_from_income_tax",
		"statistical_component",
		"do_not_include_in_total",
		"do_not_include_in_accounts",
	):
		if field in definition:
			component.set(field, definition[field])

	component.salary_component_abbr = definition["abbr"]
	component.description = f"Ethiopian payroll component: {definition['name']}"
	component.disabled = 0
	if component.is_new():
		component.insert(ignore_permissions=True)
	else:
		component.save(ignore_permissions=True)
	return component


def create_income_tax_slab(company):
	name = f"{PAYE_SLAB_PREFIX} - {company}"
	if frappe.db.exists("Income Tax Slab", name):
		return

	currency = frappe.get_cached_value("Company", company, "default_currency")
	slab = frappe.new_doc("Income Tax Slab")
	slab.name = name
	slab.company = company
	slab.effective_from = "2025-07-08"
	slab.currency = currency
	slab.allow_tax_exemption = 0
	slab.standard_tax_exemption_amount = 0
	slab.tax_relief_limit = 0
	slab.disabled = 0

	for from_amount, to_amount, percent_deduction in ANNUAL_SLABS:
		slab.append(
			"slabs",
			{
				"from_amount": from_amount,
				"to_amount": to_amount,
				"percent_deduction": percent_deduction,
			},
		)

	slab.insert(ignore_permissions=True)
	slab.submit()


def create_salary_structure(company):
	name = f"{SALARY_STRUCTURE_PREFIX} - {company}"
	if frappe.db.exists("Salary Structure", name):
		return

	structure = frappe.new_doc("Salary Structure")
	structure.name = name
	structure.company = company
	structure.currency = frappe.get_cached_value("Company", company, "default_currency")
	structure.payroll_frequency = "Monthly"
	structure.is_active = "Yes"
	structure.append(
		"earnings",
		{
			"salary_component": BASIC_COMPONENT,
			"abbr": BASIC_ABBR,
			"amount_based_on_formula": 1,
			"formula": "base",
			"depends_on_payment_days": 1,
			"is_tax_applicable": 1,
		},
	)
	structure.append(
		"deductions",
		{
			"salary_component": EMPLOYEE_PENSION_COMPONENT,
			"abbr": EMPLOYEE_PENSION_ABBR,
			"amount_based_on_formula": 1,
			"formula": f"base * {EMPLOYEE_PENSION_RATE} / 100.0",
			"depends_on_payment_days": 1,
		},
	)
	structure.append(
		"deductions",
		{
			"salary_component": INCOME_TAX_COMPONENT,
			"abbr": INCOME_TAX_ABBR,
			"variable_based_on_taxable_salary": 1,
			"depends_on_payment_days": 0,
		},
	)
	structure.append(
		"deductions",
		{
			"salary_component": EMPLOYER_PENSION_COMPONENT,
			"abbr": EMPLOYER_PENSION_ABBR,
			"amount_based_on_formula": 1,
			"formula": f"base * {EMPLOYER_PENSION_RATE} / 100.0",
			"depends_on_payment_days": 0,
			"statistical_component": 1,
			"do_not_include_in_total": 1,
			"do_not_include_in_accounts": 1,
		},
	)
	structure.insert(ignore_permissions=True)
	structure.submit()


def set_employer_pension_amount(doc, method=None):
	base = flt(doc.base)
	if not base:
		base = sum(
			flt(row.amount) for row in doc.get("earnings") or [] if row.salary_component == BASIC_COMPONENT
		)
	doc.set(EMPLOYER_PENSION_AMOUNT_FIELD, base * EMPLOYER_PENSION_RATE / 100)


def create_employer_pension_entry(doc, method=None):
	amount = flt(doc.get(EMPLOYER_PENSION_AMOUNT_FIELD))
	if amount <= 0:
		return

	expense_account = frappe.get_cached_value("Company", doc.company, EMPLOYER_PENSION_EXPENSE_ACCOUNT_FIELD)
	payable_account = frappe.get_cached_value("Company", doc.company, EMPLOYER_PENSION_PAYABLE_ACCOUNT_FIELD)
	if not expense_account or not payable_account:
		frappe.throw(
			f"Set Employer Pension Expense Account and Employer Pension Payable Account on Company {doc.company}."
		)

	existing_entry = doc.get(EMPLOYER_PENSION_JV_FIELD)
	if existing_entry and frappe.db.get_value("Journal Entry", existing_entry, "docstatus") == 1:
		return

	cost_center = doc.get("cost_center") or frappe.get_cached_value("Company", doc.company, "cost_center")
	entry = frappe.new_doc("Journal Entry")
	entry.voucher_type = "Journal Entry"
	entry.company = doc.company
	entry.posting_date = doc.posting_date or nowdate()
	entry.user_remark = f"Employer pension contribution for Salary Slip {doc.name}"
	entry.append(
		"accounts",
		{
			"account": expense_account,
			"debit_in_account_currency": amount,
			"cost_center": cost_center,
		},
	)
	entry.append(
		"accounts",
		{
			"account": payable_account,
			"credit_in_account_currency": amount,
			"cost_center": cost_center,
		},
	)
	entry.insert(ignore_permissions=True)
	entry.submit()
	doc.db_set(EMPLOYER_PENSION_JV_FIELD, entry.name, update_modified=False)


def cancel_employer_pension_entry(doc, method=None):
	entry_name = doc.get(EMPLOYER_PENSION_JV_FIELD)
	if not entry_name or not frappe.db.exists("Journal Entry", entry_name):
		return

	entry = frappe.get_doc("Journal Entry", entry_name)
	if entry.docstatus == 1:
		entry.cancel()
