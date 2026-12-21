app_name = "ethiopian_business_customizations"
app_title = "Ethiopian Business Customizations"
app_publisher = "Mezmur"
app_description = "Customizations for Ethiopian excise taxation and payroll compliance."
app_email = "mezhabesha@gmail.com"
app_license = "mit"

# Apps
# ------------------

required_apps = ["erpnext", "hrms"]

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "ethiopian_business_customizations",
# 		"logo": "/assets/ethiopian_business_customizations/logo.png",
# 		"title": "Ethiopian Business Customizations",
# 		"route": "/ethiopian_business_customizations",
# 		"has_permission": "ethiopian_business_customizations.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/ethiopian_business_customizations/css/ethiopian_business_customizations.css"
# app_include_js = "/assets/ethiopian_business_customizations/js/ethiopian_business_customizations.js"

# include js, css files in header of web template
# web_include_css = "/assets/ethiopian_business_customizations/css/ethiopian_business_customizations.css"
# web_include_js = "/assets/ethiopian_business_customizations/js/ethiopian_business_customizations.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "ethiopian_business_customizations/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "ethiopian_business_customizations/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "ethiopian_business_customizations.utils.jinja_methods",
# 	"filters": "ethiopian_business_customizations.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "ethiopian_business_customizations.install.before_install"
after_install = "ethiopian_business_customizations.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "ethiopian_business_customizations.uninstall.before_uninstall"
# after_uninstall = "ethiopian_business_customizations.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "ethiopian_business_customizations.utils.before_app_install"
# after_app_install = "ethiopian_business_customizations.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "ethiopian_business_customizations.utils.before_app_uninstall"
# after_app_uninstall = "ethiopian_business_customizations.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "ethiopian_business_customizations.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "ethiopian_business_customizations.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "ethiopian_business_customizations.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["ethiopian_business_customizations.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

override_doctype_class = {
	"Sales Invoice": "ethiopian_business_customizations.overrides.sales_invoice.CustomSalesInvoice"
}

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Salary Slip": {
		"validate": "ethiopian_business_customizations.payroll.set_employer_pension_amount",
		"on_submit": "ethiopian_business_customizations.payroll.create_employer_pension_entry",
		"on_cancel": "ethiopian_business_customizations.payroll.cancel_employer_pension_entry",
	}
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"ethiopian_business_customizations.tasks.all"
# 	],
# 	"daily": [
# 		"ethiopian_business_customizations.tasks.daily"
# 	],
# 	"hourly": [
# 		"ethiopian_business_customizations.tasks.hourly"
# 	],
# 	"weekly": [
# 		"ethiopian_business_customizations.tasks.weekly"
# 	],
# 	"monthly": [
# 		"ethiopian_business_customizations.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "ethiopian_business_customizations.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "ethiopian_business_customizations.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "ethiopian_business_customizations.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["ethiopian_business_customizations.utils.before_request"]
# after_request = ["ethiopian_business_customizations.utils.after_request"]

# Job Events
# ----------
# before_job = ["ethiopian_business_customizations.utils.before_job"]
# after_job = ["ethiopian_business_customizations.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"ethiopian_business_customizations.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []
