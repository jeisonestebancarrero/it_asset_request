# -*- coding: utf-8 -*-

import uuid

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, UserError


class ItAssetRequest(models.Model):
    """
    Modelo de solicitudes de activos TI.

    Gestiona el registro y flujo básico de solicitudes:
    borrador, enviado, aprobado y rechazado.
    """
    _name = 'it.asset.request'
    _description = 'Solicitud de Activo TI'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'
    _rec_name = 'name'

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'La referencia debe ser única.'),
        ('access_token_unique', 'unique(access_token)', 'El token de acceso debe ser único.'),
    ]

    name = fields.Char(
        string='Referencia',
        required=True,
        copy=False,
        default='New',
        readonly=True,
        index=True,
        tracking=True,
        help='Referencia interna de la solicitud.',
    )

    access_token = fields.Char(
        string='Token de acceso',
        copy=False,
        readonly=True,
        index=True,
        default=lambda self: str(uuid.uuid4()),
        help='Token público para consulta del detalle desde el sitio web.',
    )

    employee_name = fields.Char(
        string='Nombre del empleado',
        required=True,
        tracking=True,
        help='Nombre de la persona que realiza la solicitud.',
    )

    employee_email = fields.Char(
        string='Correo electrónico',
        required=True,
        tracking=True,
        help='Correo de contacto del solicitante.',
    )

    request_date = fields.Date(
        string='Fecha de solicitud',
        default=fields.Date.context_today,
        required=True,
        tracking=True,
        help='Fecha de registro de la solicitud.',
    )

    asset_type = fields.Selection(
        selection=[
            ('laptop', 'Laptop'),
            ('monitor', 'Monitor'),
            ('teclado', 'Teclado'),
            ('mouse', 'Mouse'),
            ('licencia', 'Licencia de software'),
        ],
        string='Tipo de activo',
        required=True,
        tracking=True,
        help='Tipo de activo solicitado.',
    )

    justification = fields.Text(
        string='Justificación',
        help='Motivo de la solicitud.',
    )

    priority = fields.Selection(
        selection=[
            ('baja', 'Baja'),
            ('media', 'Media'),
            ('alta', 'Alta'),
        ],
        string='Prioridad',
        default='baja',
        required=True,
        tracking=True,
        help='Nivel de prioridad de la solicitud.',
    )

    state = fields.Selection(
        selection=[
            ('draft', 'Borrador'),
            ('submitted', 'Enviado'),
            ('approved', 'Aprobado'),
            ('rejected', 'Rechazado'),
        ],
        string='Estado',
        default='draft',
        required=True,
        tracking=True,
        help='Estado actual de la solicitud.',
    )

    approved_by = fields.Many2one(
        'res.users',
        string='Aprobado por',
        readonly=True,
        tracking=True,
        help='Usuario que aprobó la solicitud.',
    )

    approval_date = fields.Datetime(
        string='Fecha de aprobación',
        readonly=True,
        tracking=True,
        help='Fecha y hora de aprobación.',
    )

    is_urgent = fields.Boolean(
        string='Urgente',
        tracking=True,
        help='Indica si la solicitud requiere atención prioritaria.',
    )

    currency_id = fields.Many2one(
        'res.currency',
        string='Moneda',
        default=lambda self: self.env.company.currency_id,
        required=True,
        readonly=True,
        help='Moneda del costo estimado.',
    )

    estimated_cost = fields.Monetary(
        string='Costo estimado',
        currency_field='currency_id',
        required=True,
        tracking=True,
        help='Valor estimado del activo solicitado.',
    )

    attachment = fields.Binary(
        string='Adjunto',
        attachment=True,
        help='Archivo de soporte de la solicitud.',
    )

    attachment_name = fields.Char(
        string='Nombre del archivo',
        help='Nombre del archivo adjunto.',
    )

    display_name_info = fields.Char(
        string='Resumen',
        compute='_compute_display_name_info',
        store=True,
        help='Resumen breve de la solicitud.',
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Asigna referencia, token y normaliza datos básicos."""
        sequence = self.env['ir.sequence']

        for vals in vals_list:
            if not vals.get('name') or vals.get('name') == 'New':
                vals['name'] = sequence.next_by_code('it.asset.request') or 'New'

            if not vals.get('access_token'):
                vals['access_token'] = str(uuid.uuid4())

            if vals.get('employee_name'):
                vals['employee_name'] = vals['employee_name'].strip()

            if vals.get('employee_email'):
                vals['employee_email'] = vals['employee_email'].strip().lower()

        return super().create(vals_list)

    def write(self, vals):
        """Normaliza datos editables antes de guardar."""
        if vals.get('employee_name'):
            vals['employee_name'] = vals['employee_name'].strip()

        if vals.get('employee_email'):
            vals['employee_email'] = vals['employee_email'].strip().lower()

        return super().write(vals)

    @api.depends('asset_type', 'employee_name', 'priority')
    def _compute_display_name_info(self):
        """Genera un resumen legible del registro."""
        asset_labels = dict(self._fields['asset_type'].selection)
        priority_labels = dict(self._fields['priority'].selection)

        for rec in self:
            asset_label = asset_labels.get(rec.asset_type, '') if rec.asset_type else ''
            employee_name = rec.employee_name or ''
            priority_label = priority_labels.get(rec.priority, '') if rec.priority else ''

            rec.display_name_info = ' - '.join(
                value for value in [asset_label, employee_name, priority_label] if value
            )

    @api.onchange('asset_type')
    def _onchange_asset_type(self):
        """Marca como urgente laptops y licencias."""
        for rec in self:
            rec.is_urgent = rec.asset_type in ('laptop', 'licencia')

    @api.constrains('estimated_cost')
    def _check_estimated_cost(self):
        """Valida que el costo sea mayor que cero."""
        for rec in self:
            if rec.estimated_cost <= 0:
                raise ValidationError(_('El costo estimado debe ser mayor que cero.'))

    @api.constrains('employee_email')
    def _check_employee_email(self):
        """Valida formato básico de correo."""
        for rec in self:
            email = (rec.employee_email or '').strip()
            if email and ('@' not in email or '.' not in email.split('@')[-1]):
                raise ValidationError(_('Debe ingresar un correo electrónico válido.'))

    def action_submit(self):
        """Envía la solicitud validando su estado y costo."""
        for rec in self:
            if rec.state != 'draft':
                raise UserError(_('Solo se puede enviar una solicitud en estado borrador.'))

            if rec.estimated_cost <= 0:
                raise UserError(_('Para enviar la solicitud, el costo estimado debe ser mayor que cero.'))

            rec.write({
                'state': 'submitted',
            })

    def action_approve(self):
        """Aprueba la solicitud y registra usuario y fecha."""
        if not self.env.user.has_group('it_asset_request.group_it_asset_request_manager'):
            raise UserError(_('No tiene permisos para aprobar solicitudes.'))

        for rec in self:
            if rec.state != 'submitted':
                raise UserError(_('Solo se puede aprobar una solicitud en estado enviado.'))

            rec.write({
                'state': 'approved',
                'approved_by': self.env.user.id,
                'approval_date': fields.Datetime.now(),
            })

    def action_reject(self):
        """Rechaza la solicitud."""
        if not self.env.user.has_group('it_asset_request.group_it_asset_request_manager'):
            raise UserError(_('No tiene permisos para rechazar solicitudes.'))

        for rec in self:
            if rec.state != 'submitted':
                raise UserError(_('Solo se puede rechazar una solicitud en estado enviado.'))

            rec.write({
                'state': 'rejected',
            })