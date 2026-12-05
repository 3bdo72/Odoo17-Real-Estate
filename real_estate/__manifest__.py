{
    "name": "Real Estate",
    "summary": "Manage properties, owners, buildings and property sales",
    "description": """
Real Estate Management System
=============================

Manage property listings together with the owners, buildings and sales behind them.

The module connects properties, owners, buildings, tags, sale orders and invoices,
and keeps a history of every state change a property goes through.
""",
    "author": "Abdelrahman Soliman",
    "category": "Custom Modules/Backend",
    "sequence": 2,
    "website": "https://github.com/3bdo72",
    "version": "17.0.1.0.0",
    "license": "AGPL-3",
    "depends": ["base", "account", "sale_management", "mail", "contacts"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/sequence.xml",
        "views/base_menu.xml",
        "views/property_view.xml",
        "views/owner_view.xml",
        "views/tag_view.xml",
        "views/sale_order_view.xml",
        "views/building_views.xml",
        "views/property_history_views.xml",
        "views/account_move_views.xml",
        "views/res_partner_views.xml",
        "wizard/change_state_wizard_views.xml",
        "report/property_report.xml",
    ],
    "assets": {
        "web.assets_backend": ["real_estate/static/src/css/property.css"],
        "web.report.assets_common": ["real_estate/static/src/css/font.css"],
    },
    "application": True,
    "installable": True,
    "auto_install": False,
}
