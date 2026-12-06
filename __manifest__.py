# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
{
    'name': 'Real Estate',
    'version': '17.0.1.0.0',
    'category': 'Services/Real Estate',
    'summary': 'Run a real estate agency from Odoo: listings, buildings, '
               'owners, agents, visits, offers and sales',
    'description': """
Real Estate
===========

One application for the whole agency: the front desk, the agents and the
manager.

* **Properties** with a reference, a type, tags, rooms, an owner, an agent,
  a price and a workflow from draft to sold.
* **Buildings** that group the listings of one address.
* **Owners** linked to contacts, with their listings and a smart button.
* **Agents** linked to employees, with a commission rate and a colour in the
  calendar.
* **Visits** in a calendar coloured per agent, with the client, the feedback
  and a state.
* **Offers** with a validity date, an accept action that reserves the
  property, and a daily job that expires the ones nobody answered.
* **Dashboard** with live KPIs, each card drilling into its list, and graph
  and pivot reporting on listings, visits and sales.

The module only depends on base, mail, hr and web, so it installs on a clean
Odoo 17 database.
""",
    'author': 'Abdelrahman Soliman',
    'maintainer': 'Abdelrahman Soliman',
    'website': 'https://github.com/3bdo72',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'mail',
        'hr',
        'web',
    ],
    'data': [
        'security/real_estate_groups.xml',
        'security/ir.model.access.csv',
        'security/real_estate_rules.xml',
        'data/real_estate_sequence.xml',
        'data/real_estate_cron.xml',
        'data/real_estate_dashboard_data.xml',
        'views/real_estate_property_views.xml',
        'views/real_estate_building_views.xml',
        'views/real_estate_owner_views.xml',
        'views/real_estate_agent_views.xml',
        'views/real_estate_tag_views.xml',
        'views/real_estate_type_views.xml',
        'views/real_estate_visit_views.xml',
        'views/real_estate_offer_views.xml',
        'views/real_estate_dashboard_views.xml',
        'views/real_estate_report_views.xml',
        'views/wizard_views.xml',
        'views/res_config_settings_views.xml',
        'views/hr_employee_views.xml',
        'report/real_estate_property_report.xml',
        'views/real_estate_menu.xml',
    ],
    'demo': [
        'demo/real_estate_demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'real_estate/static/src/scss/real_estate.scss',
        ],
    },
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': True,
    'auto_install': False,
}
