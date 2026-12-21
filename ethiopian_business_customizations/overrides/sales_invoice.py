from erpnext.accounts.doctype.sales_invoice.sales_invoice import SalesInvoice

from ethiopian_business_customizations.excise import (
	apply_excise_to_items,
	patch_taxes_and_totals,
	setup_excise_tax_rows,
)

patch_taxes_and_totals()


class CustomSalesInvoice(SalesInvoice):
	def set_taxes_and_charges(self):
		super().set_taxes_and_charges()
		setup_excise_tax_rows(self)

	def calculate_taxes_and_totals(self):
		apply_excise_to_items(self)
		super().calculate_taxes_and_totals()
