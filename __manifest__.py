# -*- coding: utf-8 -*-
{
    'name': 'Solicitudes de Activos TI',
    'version': '18.0.1.0.0',
    'summary': 'Gestión y seguimiento de solicitudes de activos TI',
    'description': """
Permite gestionar solicitudes internas de activos tecnológicos desde el sistema y el portal web.

Funciones principales:
- Registro y seguimiento de solicitudes.
- Formulario público en sitio web.
- Consulta de solicitudes por usuario.
- Flujo de estados: borrador, enviado, aprobado y rechazado.
- Generación de comprobante en PDF.
""",
    'author': 'Jeisson Esteban Carrero Cedeño',
    'license': 'LGPL-3',
    'category': 'Services',
    'depends': [
        'base',
        'website',
        'mail',
    ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/sequence.xml',
        'report/asset_request_report.xml',
        'views/asset_request_views.xml',
        'views/asset_request_menus.xml',
        'views/website_templates.xml',
    ],
    'application': True,
    'installable': True,
    'auto_install': False,
}