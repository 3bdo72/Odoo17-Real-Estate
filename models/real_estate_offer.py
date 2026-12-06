# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError


class RealEstateOffer(models.Model):
    """A price a client offers for a listing."""

    _name = 'real_estate.offer'
    _description = 'Property Offer'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date desc, id desc'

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
    currency_id = fields.Many2one('res.currency', string='Currency',
                                  related='company_id.currency_id', store=True,
                                  readonly=True)
    amount = fields.Monetary(string='Amount', currency_field='currency_id',
                             required=True, tracking=True)
    date = fields.Date(string='Offer date', required=True,
                       default=fields.Date.context_today, tracking=True)
    validity_days = fields.Integer(string='Valid for (days)', default=7)
    expiry_date = fields.Date(string='Valid until', compute='_compute_expiry_date',
                              store=True, readonly=True)
    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('sent', 'Sent'),
            ('accepted', 'Accepted'),
            ('refused', 'Refused'),
            ('expired', 'Expired'),
        ],
        string='Status', default='draft', required=True, tracking=True,
        copy=False, index=True)
    note = fields.Text(string='Note')

    @api.depends('date', 'validity_days')
    def _compute_expiry_date(self):
        for offer in self:
            if offer.date:
                offer.expiry_date = offer.date + timedelta(
                    days=offer.validity_days or 0)
            else:
                offer.expiry_date = offer.date

    @api.depends('property_id.name', 'partner_id.name', 'amount')
    def _compute_display_name(self):
        for offer in self:
            offer.display_name = '%s - %s' % (
                offer.property_id.name or '', offer.partner_id.name or '')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', '/') == '/':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'real_estate.offer') or '/'
        return super().create(vals_list)

    def action_send(self):
        for offer in self:
            if offer.state != 'draft':
                raise UserError('Only a draft offer can be sent.')
            offer.state = 'sent'
            offer.message_post(body='Offer sent to the client.')
        return True

    def action_accept(self):
        for offer in self:
            if offer.state not in ('draft', 'sent'):
                raise UserError('Only a draft or sent offer can be accepted.')
            if offer.property_id.state in ('sold', 'cancelled'):
                raise UserError('This property is no longer on the market.')
            offer.property_id.action_reserve()
            offer.property_id.final_price = offer.amount
            offer.state = 'accepted'
            offer.message_post(body='Offer accepted for %s.' % offer.amount)
        return True

    def action_refuse(self):
        for offer in self:
            if offer.state not in ('draft', 'sent'):
                raise UserError('Only a draft or sent offer can be refused.')
            offer.state = 'refused'
            offer.message_post(body='Offer refused.')
        return True

    def action_reset_to_draft(self):
        for offer in self:
            offer.state = 'draft'
        return True

    @api.model
    def _cron_expire_offers(self):
        """Expire the sent offers nobody answered before their expiry date."""
        today = fields.Date.context_today(self)
        offers = self.search([
            ('state', '=', 'sent'),
            ('expiry_date', '<', today),
        ])
        offers.write({'state': 'expired'})
        for offer in offers:
            offer.message_post(body='Offer expired on %s.' % offer.expiry_date)
        return True
