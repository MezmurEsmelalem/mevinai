import json

import frappe
from erpnext.controllers.taxes_and_totals import calculate_taxes_and_totals
from frappe.utils import flt

from ethiopian_business_customizations.constants import (
	EXCISE_ACCOUNT_FIELD,
	EXCISE_AMOUNT_FIELD,
	EXCISE_BASE_RATE_FIELD,
	EXCISE_FINAL_RATE_FIELD,
	EXCISE_RATE_FIELD,
	EXCISE_ROW_FIELD,
	EXCISE_TAX_DESCRIPTION,
	HSN_FIELD,
)


def patch_taxes_and_totals():
	if getattr(calculate_taxes_and_totals, "_ethiopian_excise_patched", False):
		return

	original_update_item_tax_map = calculate_taxes_and_totals.update_item_tax_map

	def update_item_tax_map_with_excise(self):
		original_update_item_tax_map(self)

		if self.doc.doctype != "Sales Invoice":
			return

		account = get_excise_account(self.doc.company)
		if not account:
			return

		for item in self.doc.items:
			rate = get_item_excise_rate(item)
			if not rate:
				continue

			item_tax_map = self._load_item_tax_rate(item.item_tax_rate)
			item_tax_map[account] = rate
			item.item_tax_rate = json.dumps(item_tax_map)

	calculate_taxes_and_totals.update_item_tax_map = update_item_tax_map_with_excise
	calculate_taxes_and_totals._ethiopian_excise_patched = True


def get_excise_account(company):
	return frappe.get_cached_value("Company", company, EXCISE_ACCOUNT_FIELD)


def get_item_excise_rate(item):
	rate = item.get(EXCISE_RATE_FIELD)
	if rate in (None, "") and item.get("item_code"):
		rate = frappe.get_cached_value("Item", item.item_code, EXCISE_RATE_FIELD)
	return flt(rate)


def apply_excise_to_items(doc):
	for item in doc.items:
		item.custom_excise_rate = get_item_excise_rate(item)
		item.custom_hsn = frappe.get_cached_value("Item", item.item_code, HSN_FIELD)

		base_rate = flt(item.get(EXCISE_BASE_RATE_FIELD))
		final_rate = flt(item.get(EXCISE_FINAL_RATE_FIELD))
		current_rate = flt(item.rate)

		if not base_rate or (final_rate and abs(current_rate - final_rate) > 0.005):
			base_rate = current_rate

		excise_amount = base_rate * item.custom_excise_rate / 100
		item.rate = base_rate + excise_amount
		item.custom_excise_base_rate = base_rate
		item.custom_excise_amount = excise_amount
		item.custom_rate_with_excise = item.rate


def setup_excise_tax_rows(doc):
	if not any(get_item_excise_rate(item) for item in doc.items):
		return

	account = get_excise_account(doc.company)
	if not account:
		frappe.throw(f"Set Excise Account on Company {doc.company} before using items with an excise rate.")

	excise_row = next((row for row in doc.taxes if row.get(EXCISE_ROW_FIELD)), None)
	if not excise_row:
		excise_row = doc.append(
			"taxes",
			{
				"charge_type": "On Net Total",
				"account_head": account,
				"description": EXCISE_TAX_DESCRIPTION,
			},
		)

	doc.taxes.remove(excise_row)
	doc.taxes.insert(0, excise_row)
	reindex_taxes(doc)

	excise_row.charge_type = "On Net Total"
	excise_row.account_head = account
	excise_row.description = EXCISE_TAX_DESCRIPTION
	excise_row.rate = 0
	excise_row.included_in_print_rate = 1
	excise_row.custom_is_excise = 1

	for row in doc.taxes:
		if row is excise_row or not is_vat_row(row):
			continue
		row.charge_type = "On Previous Row Total"
		row.row_id = excise_row.idx
		row.included_in_print_rate = 0
		break


def is_vat_row(row):
	if row.get(EXCISE_ROW_FIELD):
		return False
	if flt(row.rate) == 15:
		return True

	if not row.account_head:
		return False
	account_name = frappe.get_cached_value("Account", row.account_head, "account_name") or ""
	return "vat" in account_name.lower() or "value added" in account_name.lower()


def reindex_taxes(doc):
	for index, row in enumerate(doc.taxes, start=1):
		row.idx = index
