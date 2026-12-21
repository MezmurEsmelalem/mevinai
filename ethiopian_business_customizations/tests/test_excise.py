from unittest.mock import patch

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import nowdate

from ethiopian_business_customizations.constants import EXCISE_ACCOUNT_FIELD, EXCISE_RATE_FIELD, HSN_FIELD
from ethiopian_business_customizations.tests.utils import EthiopianTestMixin


class TestSalesInvoiceExcise(EthiopianTestMixin, FrappeTestCase):
	def setUp(self):
		super().setUp()
		contact_patcher = patch("erpnext.accounts.party.get_default_contact", return_value=None)
		contact_patcher.start()
		self.addCleanup(contact_patcher.stop)
		self.excise_account = self.create_account("Test Excise Duty", "Liability")
		self.vat_account = self.create_account("Test VAT", "Liability")
		frappe.db.set_value("Company", self.company, EXCISE_ACCOUNT_FIELD, self.excise_account)
		self.item = self.create_item()

	def create_item(self):
		item = frappe.new_doc("Item")
		item.item_code = f"ETB Excise {frappe.generate_hash(length=6)}"
		item.item_name = item.item_code
		item.item_group = frappe.db.get_value("Item Group", {"is_group": 0}, "name") or "Products"
		item.stock_uom = frappe.db.get_value("UOM", "Unit", "name") or frappe.db.get_value("UOM")
		item.is_stock_item = 0
		item.set(HSN_FIELD, "HSN-1001")
		item.set(EXCISE_RATE_FIELD, 5)
		item.insert(ignore_permissions=True)
		return item

	def create_invoice(self):
		customer_name = f"ETB Customer {frappe.generate_hash(length=6)}"
		customer = frappe.new_doc("Customer")
		customer.customer_name = customer_name
		customer.customer_group = (
			frappe.db.get_value("Customer Group", {"is_group": 0}, "name") or "All Customer Groups"
		)
		customer.territory = frappe.db.get_value("Territory", {"is_group": 0}, "name") or "All Territories"
		customer.insert(ignore_permissions=True)

		invoice = frappe.new_doc("Sales Invoice")
		invoice.company = self.company
		invoice.customer = customer.name
		invoice.currency = "ETB"
		invoice.conversion_rate = 1
		invoice.selling_price_list = "Standard Selling"
		invoice.price_list_currency = "ETB"
		invoice.plc_conversion_rate = 1
		invoice.posting_date = nowdate()
		invoice.due_date = nowdate()
		invoice.append(
			"items",
			{
				"item_code": self.item.name,
				"qty": 1,
				"rate": 1000,
				"income_account": self.income_account,
			},
		)
		invoice.append(
			"taxes",
			{
				"charge_type": "On Net Total",
				"account_head": self.vat_account,
				"description": "VAT",
				"rate": 15,
			},
		)
		invoice.insert(ignore_permissions=True)
		return invoice

	def test_excise_is_inclusive_and_vat_uses_inclusive_base(self):
		invoice = self.create_invoice()

		self.assertAlmostEqual(invoice.items[0].rate, 1050, places=2)
		self.assertAlmostEqual(invoice.net_total, 1000, places=2)
		self.assertAlmostEqual(invoice.grand_total, 1207.5, places=2)

		excise_row = next(row for row in invoice.taxes if row.custom_is_excise)
		vat_row = next(row for row in invoice.taxes if row.account_head == self.vat_account)

		self.assertEqual(excise_row.charge_type, "On Net Total")
		self.assertEqual(excise_row.included_in_print_rate, 1)
		self.assertAlmostEqual(excise_row.tax_amount, 50, places=2)
		self.assertEqual(vat_row.charge_type, "On Previous Row Total")
		self.assertEqual(vat_row.row_id, excise_row.idx)
		self.assertAlmostEqual(vat_row.tax_amount, 157.5, places=2)

	def test_excise_rate_is_not_compounded_on_resave(self):
		invoice = self.create_invoice()
		invoice.save()
		self.assertAlmostEqual(invoice.items[0].rate, 1050, places=2)
		self.assertAlmostEqual(invoice.grand_total, 1207.5, places=2)
