# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import api, fields, models


class RealEstateOwner(models.Model):
    """An owner is a contact with the agency profile on top of it."""

    _name = 'real_estate.owner'
    _description = 'Property Owner'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    partner_id = fields.Many2one('res.partner', string='Contact', required=True,
                                 ondelete='restrict', tracking=True, index=True)
    name = fields.Char(string='Name', related='partner_id.name', store=True,
                       readonly=False)
    ref = fields.Char(string='Reference', default='/', readonly=True,
                      copy=False, index=True)
    phone = fields.Char(string='Phone', related='partner_id.phone', readonly=False)
    mobile = fields.Char(string='Mobile', related='partner_id.mobile',
                         readonly=False)
    email = fields.Char(string='Email', related='partner_id.email', readonly=False)
    street = fields.Char(string='Street', related='partner_id.street',
                         readonly=False)
    city = fields.Char(string='City', related='partner_id.city', readonly=False)
    company_id = fields.Many2one('res.company', string='Company', required=True,
                                 index=True, default=lambda self: self.env.company)
    property_ids = fields.One2many('real_estate.property', 'owner_id',
                                   string='Properties')
    property_count = fields.Integer(compute='_compute_property_count')
    available_count = fields.Integer(string='Available',
                                     compute='_compute_property_count')
    notes = fields.Text(string='Internal notes')
    active = fields.Boolean(string='Active', default=True)

    @api.depends('property_ids', 'property_ids.state')
    def _compute_property_count(self):
        for owner in self:
            owner.property_count = len(owner.property_ids)
            owner.available_count = len(
                owner.property_ids.filtered(lambda p: p.state == 'available'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('ref', '/') == '/':
                vals['ref'] = self.env['ir.sequence'].next_by_code(
                    'real_estate.owner') or '/'
        return super().create(vals_list)

    def action_open_properties(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.name,
            'res_model': 'real_estate.property',
            'view_mode': 'tree,form,kanban',
            'domain': [('owner_id', '=', self.id)],
            'context': {'default_owner_id': self.id},
        }
