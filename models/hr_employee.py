# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import api, fields, models


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    real_estate_agent_ids = fields.One2many('real_estate.agent', 'employee_id',
                                            string='Real estate profiles')
    real_estate_agent_count = fields.Integer(
        compute='_compute_real_estate_agent_count')

    @api.depends('real_estate_agent_ids')
    def _compute_real_estate_agent_count(self):
        for employee in self:
            employee.real_estate_agent_count = len(employee.real_estate_agent_ids)

    def action_open_real_estate_agent(self):
        self.ensure_one()
        agent = self.real_estate_agent_ids[:1]
        if not agent:
            return True
        return {
            'type': 'ir.actions.act_window',
            'name': self.name,
            'res_model': 'real_estate.agent',
            'view_mode': 'form',
            'res_id': agent.id,
        }
