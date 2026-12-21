from ethiopian_business_customizations.patches.v1.create_custom_fields import (
	execute as create_custom_fields,
)
from ethiopian_business_customizations.patches.v1.setup_payroll import execute as setup_payroll


def after_install():
	create_custom_fields()
	setup_payroll()
