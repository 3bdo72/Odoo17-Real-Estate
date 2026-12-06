# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import api, fields, models


class RealEstateBuilding(models.Model):
    """A building groups the listings that share one address."""

    _name = 'real_estate.building'
    _description = 'Building'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    name = fields.Char(string='Name', required=True, tracking=True)
    code = fields.Char(string='Code', default='/', readonly=True, copy=False,
                       index=True)
    active = fields.Boolean(string='Active', default=True)
    company_id = fields.Many2one('res.company', string='Company', required=True,
                                 index=True, default=lambda self: self.env.company)
    manager_id = fields.Many2one('real_estate.agent', string='Building manager')
    street = fields.Char(string='Street')
    street2 = fields.Char(string='Street 2')
    city = fields.Char(string='City')
    zip = fields.Char(string='ZIP')
    country_id = fields.Many2one(
        'res.country', string='Country',
        default=lambda self: self.env.company.country_id)
    floors = fields.Integer(string='Floors', default=1)
    year_built = fields.Integer(string='Year built')
    description = fields.Text(string='Description')
    image_1920 = fields.Image(string='Photo', max_width=1920, max_height=1920)
    property_ids = fields.One2many('real_estate.property', 'building_id',
                                   string='Properties')
    property_count = fields.Integer(compute='_compute_property_count')
    available_count = fields.Integer(string='Available',
                                     compute='_compute_property_count')

    @api.depends('property_ids', 'property_ids.state')
    def _compute_property_count(self):
        for building in self:
            building.property_count = len(building.property_ids)
            building.available_count = len(
                building.property_ids.filtered(lambda p: p.state == 'available'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code', '/') == '/':
                vals['code'] = self.env['ir.sequence'].next_by_code(
                    'real_estate.building') or '/'
        return super().create(vals_list)

    def action_open_properties(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.name,
            'res_model': 'real_estate.property',
            'view_mode': 'tree,form,kanban',
            'domain': [('building_id', '=', self.id)],
            'context': {'default_building_id': self.id},
        }
