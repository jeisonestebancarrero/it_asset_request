# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request
from odoo.exceptions import ValidationError, UserError


class AssetRequestController(http.Controller):
    """Controlador web para creación y consulta de solicitudes TI."""

    def _model(self):
        return request.env['it.asset.request']

    def _ctx(self, values=None, error=None):
        """Contexto base para templates."""
        model = self._model()
        return {
            'asset_types': model._fields['asset_type'].selection,
            'priorities': model._fields['priority'].selection,
            'form_values': values or {},
            'error_message': error or '',
        }

    def _to_float(self, val):
        """Convierte el costo estimado a float."""
        try:
            return float((val or '').strip())
        except (TypeError, ValueError, AttributeError):
            raise ValidationError('Costo estimado inválido.')

    @http.route('/asset-request', type='http', auth='public', website=True)
    def form(self, **kw):
        """Renderiza el formulario."""
        return request.render(
            'it_asset_request.asset_request_form_template',
            self._ctx()
        )

    @http.route('/asset-request/submit', type='http', auth='public', website=True, methods=['POST'], csrf=True)
    def submit(self, **post):
        """Valida y crea la solicitud."""
        name = (post.get('employee_name') or '').strip()
        email = (post.get('employee_email') or '').strip().lower()
        asset = (post.get('asset_type') or '').strip()
        justification = (post.get('justification') or '').strip()
        priority = (post.get('priority') or 'baja').strip()
        cost_raw = post.get('estimated_cost')

        values = {
            'employee_name': name,
            'employee_email': email,
            'asset_type': asset,
            'justification': justification,
            'priority': priority,
            'estimated_cost': (cost_raw or '').strip(),
        }

        try:
            if not name:
                raise ValidationError('Ingrese el nombre.')

            if not email:
                raise ValidationError('Ingrese el correo.')

            if not asset:
                raise ValidationError('Seleccione el activo.')

            allowed_assets = {k for k, _ in self._model()._fields['asset_type'].selection}
            if asset not in allowed_assets:
                raise ValidationError('Activo inválido.')

            allowed_priority = {k for k, _ in self._model()._fields['priority'].selection}
            if priority not in allowed_priority:
                raise ValidationError('Prioridad inválida.')

            cost = self._to_float(cost_raw)
            if cost <= 0:
                raise ValidationError('El costo debe ser mayor a cero.')

            rec = self._model().sudo().create({
                'employee_name': name,
                'employee_email': email,
                'asset_type': asset,
                'justification': justification,
                'priority': priority,
                'estimated_cost': cost,
            })

            rec.action_submit()

        except (ValidationError, UserError) as e:
            return request.render(
                'it_asset_request.asset_request_form_template',
                self._ctx(values, str(e))
            )

        return request.redirect('/asset-request/%s' % rec.access_token)

    @http.route('/asset-request/<string:token>', type='http', auth='public', website=True)
    def detail(self, token, **kw):
        """Muestra el detalle por token."""
        rec = self._model().sudo().search([('access_token', '=', token)], limit=1)
        if not rec:
            return request.not_found()

        ctx = self._ctx()
        ctx.update({'request_record': rec})

        return request.render('it_asset_request.asset_request_detail_template', ctx)

    @http.route('/my/asset-requests', type='http', auth='public', website=True)
    def list(self, **kw):
        """Lista solicitudes por correo."""
        email = (kw.get('email') or '').strip().lower()
        recs = self._model().browse([])

        if email:
            recs = self._model().sudo().search(
                [('employee_email', '=', email)],
                order='request_date desc, id desc'
            )

        ctx = self._ctx()
        ctx.update({
            'email': email,
            'request_records': recs,
        })

        return request.render('it_asset_request.asset_request_list_template', ctx)