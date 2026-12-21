import frappe
from frappe.tests.utils import FrappeTestCase

from ethiopian_business_customizations.constants import (
	EXCISE_ACCOUNT_FIELD,
	EXCISE_RATE_FIELD,
	HSN_FIELD,
)
from ethiopian_business_customizations.payroll import calculate_net_pay, calculate_paye
from ethiopian_business_customizations.tests.utils import EthiopianTestMixin


class TestPayroll(EthiopianTestMixin, FrappeTestCase):
	def test_paye_bands(self):
		cases = {
			0: 0,
			2000: 0,
			3000: 150,
			4000: 300,
			5000: 500,
			7000: 900,
			10000: 1650,
			12000: 2250,
			14000: 2850,
			15000: 3200,
		}
		for monthly_income, expected_tax in cases.items():
			with self.subTest(monthly_income=monthly_income):
				self.assertAlmostEqual(calculate_paye(monthly_income), expected_tax, places=2)

	def test_net_pay_does_not_deduct_employer_pension(self):
		net_pay = calculate_net_pay(12000, 840, 2250)
		self.assertAlmostEqual(net_pay, 8910)

	def test_payroll_setup_records(self):
		self.assertTrue(frappe.db.exists("Salary Component", "Ethiopian Basic Salary"))
		self.assertTrue(frappe.db.exists("Salary Component", "Ethiopian Employee Pension"))
		self.assertTrue(frappe.db.exists("Salary Component", "Ethiopian Income Tax"))
		self.assertTrue(frappe.db.exists("Salary Component", "Ethiopian Employer Pension"))
		slab = frappe.db.get_value("Income Tax Slab", {"name": ("like", "Ethiopia PAYE 1395/2025%")})
		self.assertTrue(slab)
		self.assertEqual(str(frappe.db.get_value("Income Tax Slab", slab, "effective_from")), "2025-07-08")
		self.assertEqual(frappe.db.count("Taxable Salary Slab", {"parent": slab}), 6)

	def test_item_custom_fields_exist(self):
		self.assertTrue(frappe.get_meta("Item").has_field(HSN_FIELD))
		self.assertTrue(frappe.get_meta("Item").has_field(EXCISE_RATE_FIELD))
