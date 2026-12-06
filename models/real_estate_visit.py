# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class RealEstateVisit(models.Model):
    """A visit of a client to a property, booked with an agent."""

    _name = 'real_estate.visit'
    _description = 'Property Visit'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_start desc'

    name = fields.Char(string='Reference', default='/', readonly=True,
                       copy=False, index=True)
    property_id = fields.Many2one('real_estate.property', string='Property',
                                  required=True, ondelete='cascade',
                                  tracking=True, index=True)
    partner_id = fields.Many2one('res.partner', string='Client', required=True,
                                 ondelete='restrict', tracking=True, index=True)
    agent_id = fields.Many2one('real_estate.agent', string='Agent',
                               tracking=True, index=True)
    company_id = fields.Many2one('res.company', string='Company', required=True,
                                 index=True, default=lambda self: self.env.company)
    date_start = fields.Datetime(string='Start', required=True, tracking=True,
                                 default=fields.Datetime.now)
    duration = fields.Float(string='Duration (hours)', default=1.0)
    date_stop = fields.Datetime(string='End', compute='_compute_date_stop',
                                store=True, readonly=True)
    state = fields.Selection(
        selection=[
            ('planned', 'Planned'),
            ('done', 'Done'),
            ('cancelled', 'Cancelled'),
            ('no_show', 'No show'),
        ],
        string='Status', default='planned', required=True, tracking=True,
        copy=False, index=True)
    feedback = fields.Text(string='Client feedback')
    city = fields.Char(string='City', related='property_id.city')

    @api.depends('date_start', 'duration')
    def _compute_date_stop(self):
        for visit in self:
            if visit.date_start and visit.duration:
                visit.date_stop = visit.date_start + timedelta(
                    hours=visit.duration)
            else:
                visit.date_stop = visit.date_start

    @api.depends('property_id.name', 'partner_id.name', 'date_start')
    def _compute_display_name(self):
        for visit in self:
            visit.display_name = '%s - %s' % (
                visit.property_id.name or '', visit.partner_id.name or '')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'real_estate.visit') or '/'
        return super().create(vals_list)

    def action_done(self):
        for visit in self:
            if visit.state != 'planned':
                raise UserError('Only a planned visit can be marked as done.')
            visit.state = 'done'
        return True

    def action_cancel(self):
        for visit in self:
            if visit.state != 'planned':
                raise UserError('Only a planned visit can be cancelled.')
            visit.state = 'cancelled'
        return True

    def action_no_show(self):
        for visit in self:
            if visit.state != 'planned':
                raise UserError('Only a planned visit can be marked as no show.')
            visit.state = 'no_show'
        return True

    def action_reset_to_planned(self):
        for visit in self:
            visit.state = 'planned'
        return True
