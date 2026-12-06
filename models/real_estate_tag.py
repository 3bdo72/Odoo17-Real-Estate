# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import fields, models


class RealEstateTag(models.Model):
    """Free tags used to describe a listing (sea view, furnished...)."""

    _name = 'real_estate.tag'
    _description = 'Property Tag'
    _order = 'sequence, name'

    name = fields.Char(string='Name', required=True, translate=True)
    color = fields.Integer(string='Color Index')
    sequence = fields.Integer(string='Sequence', default=10)
    property_ids = fields.Many2many(
        'real_estate.property', 'real_estate_property_tag_rel',
        'tag_id', 'property_id', string='Properties')

    _sql_constraints = [
        ('name_uniq', 'UNIQUE(name)', 'The tag name must be unique.'),
    ]
