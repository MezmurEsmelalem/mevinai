import frappe
from frappe.utils import nowdate

from ethiopian_business_customizations.patches.v1.create_custom_fields import (
	execute as create_custom_fields,
)
from ethiopian_business_customizations.patches.v1.setup_payroll import execute as setup_payroll


class EthiopianTestMixin:
	def setUp(self):
		create_custom_fields()
		self.create_test_records()
		self.company = self.create_company()
		self.income_account = f"Sales - {self.abbr}"
		self.debit_to = f"Debtors - {self.abbr}"
		self.creditors = f"Creditors - {self.abbr}"
		frappe.db.set_value("Company", self.company, "default_receivable_account", self.debit_to)
		frappe.db.set_value("Company", self.company, "default_payable_account", self.creditors)
		setup_payroll()

	def create_test_records(self):
		if not frappe.db.exists("Currency", "ETB"):
			currency = frappe.new_doc("Currency")
			currency.name = "ETB"
			currency.currency_name = "Ethiopian Birr"
			currency.fraction_units = "Cent"
			currency.number_of_decimal_places = 2
			currency.symbol = "Br"
			currency.insert(ignore_permissions=True)

		if not frappe.db.exists("Price List", "Standard Selling"):
			price_list = frappe.new_doc("Price List")
			price_list.price_list_name = "Standard Selling"
			price_list.currency = "ETB"
			price_list.selling = 1
			price_list.insert(ignore_permissions=True)

		if not frappe.db.exists("Currency Exchange", {"from_currency": "INR", "to_currency": "ETB"}):
			exchange = frappe.new_doc("Currency Exchange")
			exchange.from_currency = "INR"
			exchange.to_currency = "ETB"
			exchange.exchange_rate = 1
			exchange.date = nowdate()
			exchange.insert(ignore_permissions=True)

		if not frappe.db.exists("Warehouse Type", "Transit"):
			warehouse_type = frappe.new_doc("Warehouse Type")
			warehouse_type.name = "Transit"
			warehouse_type.insert(ignore_permissions=True)

		for doctype, name_field, name in (
			("Item Group", "item_group_name", "Products"),
			("UOM", "uom_name", "Unit"),
			("Customer Group", "customer_group_name", "All Customer Groups"),
			("Territory", "territory_name", "All Territories"),
		):
			if frappe.db.exists(doctype, name):
				continue
			record = frappe.new_doc(doctype)
			record.set(name_field, name)
			record.insert(ignore_permissions=True)

	def create_company(self):
		self.abbr = f"ETB{frappe.generate_hash(length=3)}".upper()
		company_name = f"_Test ETB {frappe.generate_hash(length=6)}"
		company = frappe.get_doc(
			{
				"doctype": "Company",
				"company_name": company_name,
				"abbr": self.abbr,
				"country": "Ethiopia",
				"default_currency": "ETB",
				"create_chart_of_accounts_based_on": "Standard Template",
				"chart_of_accounts": "Standard",
			}
		).insert(ignore_permissions=True)
		return company.name

	def create_account(self, account_name, root_type, parent_account=None, account_type=None):
		name = f"{account_name} - {self.abbr}"
		if frappe.db.exists("Account", name):
			return name

		if not parent_account:
			parent_account = frappe.db.get_value(
				"Account", {"company": self.company, "is_group": 1, "root_type": root_type}, "name"
			)

		account = frappe.new_doc("Account")
		account.account_name = account_name
		account.company = self.company
		account.root_type = root_type
		account.parent_account = parent_account
		if account_type:
			account.account_type = account_type
		account.insert(ignore_permissions=True)
		return account.name
