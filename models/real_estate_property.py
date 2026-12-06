# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class RealEstateProperty(models.Model):
    """A listing: the property itself, its rooms, visits and offers."""

    _name = 'real_estate.property'
    _description = 'Property'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'state, name'
    _rec_name = 'name'

    name = fields.Char(string='Title', required=True, tracking=True, index=True)
    ref = fields.Char(string='Reference', default='/', readonly=True, copy=False,
                      index=True)
    active = fields.Boolean(string='Active', default=True)
    company_id = fields.Many2one('res.company', string='Company', required=True,
                                 index=True, default=lambda self: self.env.company)
    currency_id = fields.Many2one('res.currency', string='Currency',
                                  related='company_id.currency_id', store=True,
                                  readonly=True)
    type_id = fields.Many2one('real_estate.property.type', string='Type',
                              required=True, tracking=True, index=True)
    tag_ids = fields.Many2many('real_estate.tag', 'real_estate_property_tag_rel',
                               'property_id', 'tag_id', string='Tags')
    building_id = fields.Many2one('real_estate.building', string='Building',
                                  index=True, tracking=True)
    owner_id = fields.Many2one('real_estate.owner', string='Owner', required=True,
                               tracking=True, index=True)
    agent_id = fields.Many2one('real_estate.agent', string='Agent',
                               tracking=True, index=True)
    owner_phone = fields.Char(string='Owner phone',
                              related='owner_id.phone', readonly=False)
    owner_email = fields.Char(string='Owner email',
                              related='owner_id.email', readonly=False)

    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('available', 'Available'),
            ('reserved', 'Reserved'),
            ('sold', 'Sold'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status', default='draft', required=True, tracking=True,
        copy=False, index=True)

    price = fields.Monetary(string='Asking price', currency_field='currency_id',
                            tracking=True)
    final_price = fields.Monetary(string='Sale price',
                                  currency_field='currency_id', tracking=True)
    difference = fields.Monetary(string='Difference',
                                 currency_field='currency_id',
                                 compute='_compute_difference', store=True)
    price_per_sqm = fields.Monetary(string='Price per m2',
                                    currency_field='currency_id',
                                    compute='_compute_price_per_sqm', store=True)

    street = fields.Char(string='Street')
    city = fields.Char(string='City')
    zip = fields.Char(string='ZIP')
    country_id = fields.Many2one(
        'res.country', string='Country',
        default=lambda self: self.env.company.country_id)
    floor = fields.Integer(string='Floor')
    orientation = fields.Selection(
        selection=[
            ('north', 'North'),
            ('south', 'South'),
            ('east', 'East'),
            ('west', 'West'),
        ],
        string='Orientation')

    area = fields.Float(string='Area (m2)', tracking=True)
    bedrooms = fields.Integer(string='Bedrooms',
                              compute='_compute_room_counts', store=True)
    bathrooms = fields.Integer(string='Bathrooms',
                               compute='_compute_room_counts', store=True)
    garage = fields.Boolean(string='Garage')
    garden = fields.Boolean(string='Garden')
    garden_area = fields.Float(string='Garden area (m2)')
    year_built = fields.Char(string='Year built', size=4)
    condition = fields.Selection(
        selection=[
            ('new', 'New'),
            ('good', 'Good'),
            ('needs_work', 'Needs work'),
        ],
        string='Condition', default='good')
    description = fields.Html(string='Description')
    image_1920 = fields.Image(string='Cover photo', max_width=1920,
                              max_height=1920)

    date_listed = fields.Date(string='Listed on', default=fields.Date.context_today,
                              tracking=True)
    date_sold = fields.Date(string='Sold on', readonly=True, copy=False)
    days_on_market = fields.Integer(string='Days on market',
                                    compute='_compute_days_on_market')
    is_late = fields.Boolean(string='On the market too long',
                             compute='_compute_days_on_market',
                             search='_search_is_late')

    room_ids = fields.One2many('real_estate.property.room', 'property_id',
                               string='Rooms')
    visit_ids = fields.One2many('real_estate.visit', 'property_id',
                                string='Visits')
    offer_ids = fields.One2many('real_estate.offer', 'property_id',
                                string='Offers')
    visit_count = fields.Integer(compute='_compute_counts')
    offer_count = fields.Integer(compute='_compute_counts')

    _sql_constraints = [
        ('ref_uniq', 'UNIQUE(ref)', 'The property reference must be unique.'),
        ('price_positive', 'CHECK(price >= 0)',
         'The asking price cannot be negative.'),
        ('area_positive', 'CHECK(area >= 0)', 'The area cannot be negative.'),
    ]

    # ------------------------------------------------------------- computed
    @api.depends('room_ids', 'room_ids.room_type')
    def _compute_room_counts(self):
        for property_record in self:
            rooms = property_record.room_ids
            property_record.bedrooms = len(
                rooms.filtered(lambda r: r.room_type == 'bedroom'))
            property_record.bathrooms = len(
                rooms.filtered(lambda r: r.room_type == 'bathroom'))

    @api.depends('price', 'final_price')
    def _compute_difference(self):
        for property_record in self:
            property_record.difference = (
                property_record.final_price - property_record.price)

    @api.depends('price', 'area')
    def _compute_price_per_sqm(self):
        for property_record in self:
            property_record.price_per_sqm = (
                property_record.price / property_record.area
                if property_record.area else 0.0)

    @api.depends('date_listed', 'state', 'company_id.property_late_days')
    def _compute_days_on_market(self):
        today = fields.Date.context_today(self)
        for property_record in self:
            if property_record.date_listed:
                property_record.days_on_market = (
                    today - property_record.date_listed).days
            else:
                property_record.days_on_market = 0
            late_days = property_record.company_id.property_late_days or 90
            property_record.is_late = (
                property_record.state in ('draft', 'available')
                and property_record.days_on_market > late_days)

    @api.depends('visit_ids', 'offer_ids')
    def _compute_counts(self):
        for property_record in self:
            property_record.visit_count = len(property_record.visit_ids)
            property_record.offer_count = len(property_record.offer_ids)

    @api.depends('name', 'ref')
    def _compute_display_name(self):
        for property_record in self:
            if property_record.ref and property_record.ref != '/':
                property_record.display_name = '%s [%s]' % (
                    property_record.name, property_record.ref)
            else:
                property_record.display_name = property_record.name or ''

    def _search_is_late(self, operator, value):
        """Make the late flag searchable: it is computed, not stored."""
        late_days = self.env.company.property_late_days or 90
        limit = fields.Date.context_today(self) - timedelta(days=late_days)
        late_domain = [('state', 'in', ('draft', 'available')),
                       ('date_listed', '<', limit)]
        wanted = (operator == '=' and value) or (operator == '!=' and not value)
        if wanted:
            return late_domain
        return ['|', ('state', 'not in', ('draft', 'available')),
                ('date_listed', '>=', limit)]

    # ----------------------------------------------------------- constraints
    @api.constrains('state', 'final_price')
    def _check_sold_price(self):
        for property_record in self:
            if property_record.state == 'sold' and property_record.final_price <= 0:
                raise ValidationError(
                    'A sold property needs a sale price above zero.')

    @api.constrains('date_listed')
    def _check_date_listed(self):
        today = fields.Date.context_today(self)
        for property_record in self:
            if property_record.date_listed and property_record.date_listed > today:
                raise ValidationError(
                    'The listing date cannot be in the future.')

    # --------------------------------------------------------------- create
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('ref', '/') == '/':
                vals['ref'] = self.env['ir.sequence'].next_by_code(
                    'real_estate.property') or '/'
        return super().create(vals_list)

    # -------------------------------------------------------------- buttons
    def action_mark_available(self):
        for property_record in self:
            if property_record.state != 'draft':
                raise UserError('Only a draft listing can be published.')
            if property_record.price <= 0:
                raise UserError('Set an asking price before publishing.')
            property_record.state = 'available'
            property_record.message_post(
                body='Listing published on the market.')
        return True

    def action_reserve(self):
        for property_record in self:
            if property_record.state not in ('draft', 'available'):
                raise UserError('Only a draft or available listing can be reserved.')
            property_record.state = 'reserved'
            property_record.message_post(body='Listing reserved for a client.')
        return True

    def action_sell(self):
        for property_record in self:
            if property_record.state not in ('available', 'reserved'):
                raise UserError('Only an available or reserved listing can be sold.')
            if property_record.final_price <= 0:
                accepted = property_record.offer_ids.filtered(
                    lambda o: o.state == 'accepted')
                if accepted:
                    property_record.final_price = accepted[0].amount
            if property_record.final_price <= 0:
                raise UserError('Set the sale price before marking the sale.')
            property_record.write({
                'state': 'sold',
                'date_sold': fields.Date.context_today(property_record),
            })
            property_record.message_post(
                body='Property sold for %s.' % property_record.final_price)
        return True

    def action_cancel(self):
        for property_record in self:
            if property_record.state == 'sold':
                raise UserError('A sold property cannot be cancelled.')
            property_record.state = 'cancelled'
            property_record.message_post(body='Listing cancelled.')
        return True

    def action_reset_to_draft(self):
        for property_record in self:
            property_record.write({'state': 'draft', 'date_sold': False})
        return True

    def action_open_visits(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Visits',
            'res_model': 'real_estate.visit',
            'view_mode': 'calendar,tree,form',
            'domain': [('property_id', '=', self.id)],
            'context': {'default_property_id': self.id,
                        'default_agent_id': self.agent_id.id},
        }

    def action_open_offers(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Offers',
            'res_model': 'real_estate.offer',
            'view_mode': 'tree,form',
            'domain': [('property_id', '=', self.id)],
            'context': {'default_property_id': self.id,
                        'default_agent_id': self.agent_id.id},
        }

    def action_schedule_visit(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Schedule a visit',
            'res_model': 'real_estate.schedule.visit.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_property_id': self.id,
                        'default_agent_id': self.agent_id.id},
        }

    def action_change_state(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Change the status',
            'res_model': 'real_estate.change.state.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_property_id': self.id,
                        'default_state': self.state},
        }

    # ----------------------------------------------------------------- cron
    @api.model
    def _cron_flag_late_listings(self):
        """Put an activity on the agent of every listing that sits too long."""
        late_properties = self.search([
            ('state', 'in', ('draft', 'available')),
        ]).filtered(lambda p: p.is_late)
        activity_type = self.env.ref('mail.mail_activity_data_todo')
        for property_record in late_properties:
            agent = property_record.agent_id
            user = agent.user_id or self.env.user
            already = property_record.activity_ids.filtered(
                lambda a: a.summary == 'Listing on the market for too long')
            if already:
                continue
            property_record.activity_schedule(
                activity_type_id=activity_type.id,
                summary='Listing on the market for too long',
                note='This listing has been on the market for %s days.'
                     % property_record.days_on_market,
                user_id=user.id,
            )
        return True


class RealEstatePropertyRoom(models.Model):
    """A room inside a property, so the surface is broken down."""

    _name = 'real_estate.property.room'
    _description = 'Property Room'
    _order = 'property_id, room_type, name'

    name = fields.Char(string='Name', required=True)
    room_type = fields.Selection(
        selection=[
            ('bedroom', 'Bedroom'),
            ('bathroom', 'Bathroom'),
            ('kitchen', 'Kitchen'),
            ('living', 'Living room'),
            ('balcony', 'Balcony'),
            ('garden', 'Garden'),
            ('garage', 'Garage'),
            ('other', 'Other'),
        ],
        string='Type', required=True, default='bedroom')
    area = fields.Float(string='Area (m2)')
    floor = fields.Integer(string='Floor')
    description = fields.Char(string='Description')
    property_id = fields.Many2one('real_estate.property', string='Property',
                                  required=True, ondelete='cascade', index=True)
    company_id = fields.Many2one('res.company', string='Company',
                                 related='property_id.company_id', store=True,
                                 index=True)
