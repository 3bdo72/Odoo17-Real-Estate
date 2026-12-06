# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from datetime import timedelta

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class RealEstateDashboard(models.Model):
    """Single record holding the live agency KPIs."""

    _name = 'real_estate.dashboard'
    _description = 'Real Estate Dashboard'

    name = fields.Char(string='Dashboard', default='Real Estate Dashboard',
                       required=True)
    company_id = fields.Many2one('res.company', string='Company', required=True,
                                 index=True, default=lambda self: self.env.company)
    currency_id = fields.Many2one('res.currency', string='Currency',
                                  related='company_id.currency_id', store=True,
                                  readonly=True)

    available_count = fields.Integer(string='Available listings',
                                     compute='_compute_kpi')
    reserved_count = fields.Integer(string='Reserved', compute='_compute_kpi')
    sold_month_count = fields.Integer(string='Sold this month',
                                      compute='_compute_kpi')
    sold_month_value = fields.Monetary(string='Sales this month',
                                       currency_field='currency_id',
                                       compute='_compute_kpi')
    new_listing_count = fields.Integer(string='New listings',
                                       compute='_compute_kpi')
    visits_today_count = fields.Integer(string='Visits today',
                                        compute='_compute_kpi')
    offers_pending_count = fields.Integer(compute='_compute_kpi')
    late_count = fields.Integer(compute='_compute_kpi')
    avg_days_on_market = fields.Float(string='Average days on market',
                                      compute='_compute_kpi')

    today_visit_ids = fields.Many2many('real_estate.visit', string="Today's visits",
                                       compute='_compute_lists')
    pending_offer_ids = fields.Many2many('real_estate.offer',
                                         string='Offers waiting',
                                         compute='_compute_lists')
    late_property_ids = fields.Many2many('real_estate.property',
                                         string='On the market too long',
                                         compute='_compute_lists')

    @api.depends('company_id')
    def _compute_kpi(self):
        today = fields.Date.context_today(self)
        month_start = today.replace(day=1)
        next_month = month_start + relativedelta(months=1)
        Property = self.env['real_estate.property']
        for dashboard in self:
            company = [('company_id', '=', dashboard.company_id.id)]
            dashboard.available_count = Property.search_count(
                company + [('state', '=', 'available')])
            dashboard.reserved_count = Property.search_count(
                company + [('state', '=', 'reserved')])
            sold = Property.search(company + [
                ('state', '=', 'sold'),
                ('date_sold', '>=', month_start),
                ('date_sold', '<', next_month),
            ])
            dashboard.sold_month_count = len(sold)
            dashboard.sold_month_value = sum(sold.mapped('final_price'))
            dashboard.new_listing_count = Property.search_count(company + [
                ('date_listed', '>=', month_start),
                ('date_listed', '<', next_month),
            ])
            dashboard.visits_today_count = self.env['real_estate.visit'].search_count(
                company + [
                    ('date_start', '>=', today),
                    ('date_start', '<', today + timedelta(days=1)),
                    ('state', '=', 'planned'),
                ])
            dashboard.offers_pending_count = self.env['real_estate.offer'].search_count(
                company + [('state', 'in', ('draft', 'sent'))])
            late = Property.search(company + [
                ('state', 'in', ('draft', 'available')),
            ]).filtered(lambda p: p.is_late)
            dashboard.late_count = len(late)
            on_market = Property.search(company + [
                ('state', 'in', ('available', 'reserved')),
            ])
            dashboard.avg_days_on_market = (
                sum(on_market.mapped('days_on_market')) / len(on_market)
                if on_market else 0.0)

    @api.depends('company_id')
    def _compute_lists(self):
        today = fields.Date.context_today(self)
        for dashboard in self:
            company = [('company_id', '=', dashboard.company_id.id)]
            dashboard.today_visit_ids = self.env['real_estate.visit'].search(
                company + [
                    ('date_start', '>=', today),
                    ('date_start', '<', today + timedelta(days=1)),
                ], order='date_start')
            dashboard.pending_offer_ids = self.env['real_estate.offer'].search(
                company + [('state', 'in', ('draft', 'sent'))],
                order='date desc', limit=10)
            late = self.env['real_estate.property'].search(company + [
                ('state', 'in', ('draft', 'available')),
            ]).filtered(lambda p: p.is_late)
            dashboard.late_property_ids = late[:10]

    # ------------------------------------------------------------- drill down
    def _open_properties(self, name, domain):
        return {
            'type': 'ir.actions.act_window',
            'name': name,
            'res_model': 'real_estate.property',
            'view_mode': 'tree,form,kanban',
            'domain': domain,
        }

    def action_open_available(self):
        return self._open_properties('Available listings',
                                     [('state', '=', 'available')])

    def action_open_reserved(self):
        return self._open_properties('Reserved listings',
                                     [('state', '=', 'reserved')])

    def action_open_late(self):
        return self._open_properties(
            'On the market too long',
            [('state', 'in', ('draft', 'available'))])

    def action_open_new_listings(self):
        today = fields.Date.context_today(self)
        month_start = today.replace(day=1)
        return self._open_properties(
            'New listings this month',
            [('date_listed', '>=', month_start)])

    def action_open_sold_month(self):
        today = fields.Date.context_today(self)
        month_start = today.replace(day=1)
        next_month = month_start + relativedelta(months=1)
        return self._open_properties(
            'Sold this month',
            [('state', '=', 'sold'), ('date_sold', '>=', month_start),
             ('date_sold', '<', next_month)])

    def action_open_visits_today(self):
        today = fields.Date.context_today(self)
        return {
            'type': 'ir.actions.act_window',
            'name': "Today's visits",
            'res_model': 'real_estate.visit',
            'view_mode': 'tree,form,calendar',
            'domain': [('date_start', '>=', today),
                       ('date_start', '<', today + timedelta(days=1))],
        }

    def action_open_offers_pending(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Offers waiting',
            'res_model': 'real_estate.offer',
            'view_mode': 'tree,form',
            'domain': [('state', 'in', ('draft', 'sent'))],
        }

    @api.model
    def action_open_dashboard(self):
        """Open the single dashboard record of the current company."""
        dashboard = self.search([('company_id', '=', self.env.company.id)], limit=1)
        if not dashboard:
            dashboard = self.create({'company_id': self.env.company.id})
        return {
            'type': 'ir.actions.act_window',
            'name': 'Dashboard',
            'res_model': 'real_estate.dashboard',
            'view_mode': 'form',
            'res_id': dashboard.id,
            'target': 'current',
        }
