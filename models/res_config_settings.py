# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    property_late_days = fields.Integer(
        string='Days before a listing is flagged',
        related='company_id.property_late_days', readonly=False)
    property_offer_validity_days = fields.Integer(
        string='Default offer validity (days)',
        related='company_id.property_offer_validity_days', readonly=False)
