# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class RealEstateScheduleVisitWizard(models.TransientModel):
    """Book a visit for a client on a property."""

    _name = 'real_estate.schedule.visit.wizard'
    _description = 'Schedule a Visit'

    property_id = fields.Many2one('real_estate.property', string='Property',
                                  required=True, ondelete='cascade')
    partner_id = fields.Many2one('res.partner', string='Client', required=True,
                                 ondelete='restrict')
    agent_id = fields.Many2one('real_estate.agent', string='Agent',
                               required=True)
    date_start = fields.Datetime(string='Start', required=True,
                                 default=lambda self: fields.Datetime.now()
                                 + timedelta(days=1))
    duration = fields.Float(string='Duration (hours)', default=1.0)
    note = fields.Text(string='Note')

    def action_schedule(self):
        self.ensure_one()
        if self.property_id.state in ('sold', 'cancelled'):
            raise UserError('This property is no longer on the market.')
        visit = self.env['real_estate.visit'].create({
            'property_id': self.property_id.id,
            'partner_id': self.partner_id.id,
            'agent_id': self.agent_id.id,
            'date_start': self.date_start,
            'duration': self.duration,
            'feedback': self.note,
        })
        self.property_id.message_post(
            body='Visit booked with %s on %s.' % (
                self.partner_id.name,
                fields.Datetime.to_string(self.date_start)))
        return {
            'type': 'ir.actions.act_window',
            'name': 'Visit',
            'res_model': 'real_estate.visit',
            'view_mode': 'form',
            'res_id': visit.id,
            'target': 'current',
        }
