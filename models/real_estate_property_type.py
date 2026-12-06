# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import api, fields, models


class RealEstatePropertyType(models.Model):
    """Kind of property: apartment, villa, office, land."""

    _name = 'real_estate.property.type'
    _description = 'Property Type'
    _order = 'sequence, name'

    name = fields.Char(string='Name', required=True, translate=True)
    code = fields.Char(string='Code', required=True)
    sequence = fields.Integer(string='Sequence', default=10)
    description = fields.Text(string='Description')
    property_ids = fields.One2many('real_estate.property', 'type_id',
                                   string='Properties')
    property_count = fields.Integer(compute='_compute_property_count')
    active = fields.Boolean(string='Active', default=True)

    _sql_constraints = [
        ('code_uniq', 'UNIQUE(code)', 'The type code must be unique.'),
    ]

    @api.depends('property_ids')
    def _compute_property_count(self):
        for property_type in self:
            property_type.property_count = len(property_type.property_ids)
