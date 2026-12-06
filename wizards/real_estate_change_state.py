# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import api, fields, models
from odoo.exceptions import UserError


class RealEstateChangeStateWizard(models.TransientModel):
    """Change the status of a listing and record why."""

    _name = 'real_estate.change.state.wizard'
    _description = 'Change Property Status'

    property_id = fields.Many2one('real_estate.property', string='Property',
                                  required=True, ondelete='cascade')
    current_state = fields.Selection(related='property_id.state',
                                     string='Current status', readonly=True)
    new_state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('available', 'Available'),
            ('reserved', 'Reserved'),
            ('sold', 'Sold'),
            ('cancelled', 'Cancelled'),
        ],
        string='New status', required=True)
    reason = fields.Text(string='Reason', required=True)
    sale_price = fields.Monetary(string='Sale price',
                                 currency_field='currency_id')
    currency_id = fields.Many2one('res.currency',
                                  related='property_id.currency_id')

    def action_confirm(self):
        self.ensure_one()
        property_record = self.property_id
        if self.new_state == property_record.state:
            raise UserError('The property already has this status.')
        values = {'state': self.new_state}
        if self.new_state == 'sold':
            if not self.sale_price:
                raise UserError('A sale needs a sale price.')
            values.update({
                'final_price': self.sale_price,
                'date_sold': fields.Date.context_today(self),
            })
        if self.new_state in ('draft', 'cancelled'):
            values['date_sold'] = False
        property_record.write(values)
        property_record.message_post(
            body='Status changed from %s to %s. Reason: %s' % (
                dict(property_record._fields['state'].selection).get(
                    self.current_state),
                dict(property_record._fields['state'].selection).get(
                    self.new_state),
                self.reason,
            ))
        return {'type': 'ir.actions.act_window_close'}
