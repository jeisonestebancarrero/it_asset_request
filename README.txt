# Solicitudes de Activos TI - Odoo 18

## Descripción

Módulo para gestionar solicitudes de activos tecnológicos desde backoffice y sitio web.  
Permite registrar solicitudes, consultarlas, gestionarlas por estado y generar un comprobante en PDF.

---

## Instalación

1. Copiar la carpeta `it_asset_request` en la ruta de addons.
2. Reiniciar el servicio de Odoo.
3. Actualizar la lista de aplicaciones.
4. Instalar el módulo **Solicitudes de Activos TI**.

Dependencias:
- base
- website
- mail

---

## Pruebas funcionales

### Backoffice

- Ingresar al menú de solicitudes.
- Crear un registro.
- Validar:
  - generación automática de referencia
  - costo obligatorio y mayor que cero

- Probar flujo:
  - Enviar solicitud
  - Aprobar o rechazar (usuario con permisos)

---

### Website

#### Crear solicitud
- Acceder a: `/asset-request`
- Registrar una solicitud con datos válidos.
- Validar:
  - creación correcta
  - redirección al detalle

#### Validaciones
- Enviar datos incompletos o costo inválido.
- Verificar que:
  - se muestra mensaje de error
  - no se pierden los datos ingresados

#### Consulta de solicitudes
- Acceder a: `/my/asset-requests`
- Ingresar el correo usado en la solicitud.
- Validar:
  - listado de solicitudes asociadas
  - acceso al detalle desde cada registro

---

### Detalle y reporte

- Abrir una solicitud desde website o backoffice.
- Verificar la información.
- Generar el PDF desde la opción de impresión.

---

## Seguridad

Se definieron dos niveles:

- Usuario: acceso general al módulo
- Aprobador: puede aprobar o rechazar solicitudes

El detalle en website no usa el ID del registro, sino un `access_token`, para evitar exposición directa.

---

## Decisiones tomadas

- La lógica de negocio se mantiene en el modelo (validaciones y cambios de estado).
- El controller solo gestiona la entrada HTTP y delega en el modelo.
- Se validan datos tanto en frontend como en backend.
- El costo estimado es obligatorio y debe ser mayor que cero.
- Se normaliza el correo para mantener consistencia en búsquedas.
- Se usa `sudo()` en rutas públicas por tratarse de website.
- Se implementó manejo de `form_values` para conservar datos en caso de error.
- El acceso al detalle se realiza por token en lugar de ID.

---

## Supuestos

- No se utilizó relación directa con el modelo de empleados (`hr.employee`) para mantener el alcance simple.

- En un entorno productivo, la solicitud estaría relacionada con un empleado o contacto (`res.partner`), permitiendo trazabilidad real por usuario.

- En ese escenario, se implementaría acceso mediante portal, de forma que cada usuario autenticado consulte únicamente sus solicitudes, mejorando seguridad y control.

- La consulta actual por correo se definió como un mecanismo simple adecuado para la prueba técnica.

- El flujo funcional es básico: borrador → enviado → aprobado / rechazado.

---

## Rutas principales

- Formulario: `/asset-request`
- Envío: `/asset-request/submit`
- Detalle: `/asset-request/<token>`
- Consulta: `/my/asset-requests`

---

## Notas

El módulo está diseñado para ser simple, mantenible y alineado con la arquitectura estándar de Odoo.