# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import api, fields, models


class RealEstateAgent(models.Model):
    """A sales agent is an employee with an agency profile."""

    _name = 'real_estate.agent'
    _description = 'Sales Agent'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    employee_id = fields.Many2one('hr.employee', string='Employee',
                                  required=True, ondelete='cascade',
                                  tracking=True, index=True)
    name = fields.Char(string='Name', related='employee_id.name', store=True,
                       readonly=False)
    user_id = fields.Many2one('res.users', string='User',
                              related='employee_id.user_id', store=True)
    work_phone = fields.Char(string='Work phone',
                             related='employee_id.work_phone', readonly=False)
    work_email = fields.Char(string='Work email',
                             related='employee_id.work_email', readonly=False)
    image_1920 = fields.Image(string='Photo', related='employee_id.image_1920',
                              readonly=False)
    color = fields.Integer(string='Color', default=1)
    commission_rate = fields.Float(string='Commission (%)', default=2.0)
    company_id = fields.Many2one('res.company', string='Company', required=True,
                                 index=True, default=lambda self: self.env.company)
    property_ids = fields.One2many('real_estate.property', 'agent_id',
                                   string='Listings')
    visit_ids = fields.One2many('real_estate.visit', 'agent_id', string='Visits')
    property_count = fields.Integer(compute='_compute_counts')
    visit_count = fields.Integer(compute='_compute_counts')
    sold_count = fields.Integer(string='Sold', compute='_compute_counts')
    active = fields.Boolean(string='Active', default=True)

    @api.depends('property_ids', 'property_ids.state', 'visit_ids')
    def _compute_counts(self):
        for agent in self:
            agent.property_count = len(agent.property_ids)
            agent.visit_count = len(agent.visit_ids)
            agent.sold_count = len(
                agent.property_ids.filtered(lambda p: p.state == 'sold'))

    def action_open_properties(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.name,
            'res_model': 'real_estate.property',
            'view_mode': 'tree,form,kanban',
            'domain': [('agent_id', '=', self.id)],
            'context': {'default_agent_id': self.id},
        }

    def action_open_visits(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.name,
            'res_model': 'real_estate.visit',
            'view_mode': 'calendar,tree,form',
            'domain': [('agent_id', '=', self.id)],
            'context': {'default_agent_id': self.id},
        }
