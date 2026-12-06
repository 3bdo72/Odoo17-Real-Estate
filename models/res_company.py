# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    property_late_days = fields.Integer(
        string='Days before a listing is flagged', default=90)
    property_offer_validity_days = fields.Integer(
        string='Default offer validity (days)', default=7)
