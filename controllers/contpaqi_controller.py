import logging
from odoo import http, fields
from odoo.http import request
from datetime import datetime

_logger = logging.getLogger(__name__)

class ContpaqiDocumentController(http.Controller):

    # ---------------------------
    # Helpers
    # ---------------------------

    def _build_move_list(self, stock):
        """Construye lista de movimientos del picking"""
        move_list = []
        subtotal, taxes, total = 0, 0, 0
        payment_term = ''

        for line in stock.move_ids_without_package:
            move_list.append({
                "NoIdentificacion": line.id,
                "Descripcion": line.name,
                "ClaveSAT": "01010101",
                "ClaveUnidad": line.product_uom.name,
                "Cantidad": line.product_uom_qty,
                "ValorUnitario": line.product_id.list_price,
                "Almacen01": line.warehouse_contpaqi or '',
                "Almacen02": line.warehouse2_contpaqi or '',
                "Clasificacion01": line.classification01 or '',
                "Clasificacion02": line.classification02 or '',
                "Clasificacion03": line.classification03 or '',
            })

            # Si viene de una compra, calcular totales
            if stock.purchase_id:
                payment_term = (
                    stock.purchase_id.payment_term_id.name
                    if stock.purchase_id.payment_term_id else ''
                )
                for p_line in stock.purchase_id.order_line:
                    if line.product_id == p_line.product_id:
                        subtotal += p_line.price_subtotal
                        total += p_line.price_total
                        taxes = total - subtotal

        return move_list, subtotal, taxes, total, payment_term

    def _build_document_dict(self, stock):
        """Construye el diccionario completo de un documento"""
        move_list, subtotal, taxes, total, payment_term = self._build_move_list(stock)

        return {
            "Encabezado": {
                "IdOdoo": stock.id,
                "Estatus": stock.status_contpaqi,
                "CodigoConceptoCi": stock.code_contpaqi,
                "Serie": "",
                "Folio": "",
                "Fecha": stock.scheduled_date.strftime('%Y-%m-%d'),
                "Vencimiento": stock.date_deadline.strftime('%Y-%m-%d') if stock.date_deadline else '',
                "MetodoPago": "PUE",
                "FormaPago": payment_term,
                "UsoCFDI": "G01",
                "Subtotal": subtotal,
                "Impuestos": taxes,
                "Total": total,
                "TimeStamp": fields.Datetime.now().strftime('%Y-%m-%dT%H:%M:%S'),
                "Observaciones": stock.note or '',
                "Referencias": stock.origin or '',
                "CTextoE01": stock.ctexte01_contpaqi or '',
                "CTextoE02": stock.ctexte02_contpaqi or '',
                "CTextoE03": stock.ctexte03_contpaqi or ''
            },
            "ClienteProveedor": {
                "Codigo": stock.partner_id.id,
                "Nombre": stock.partner_id.name,
                "Rfc": stock.partner_id.vat or '',
                "RegimenFiscal": stock.partner_id.l10n_mx_edi_fiscal_regime or '',
                "Email": stock.partner_id.email or '',
                "Telefono": stock.partner_id.phone or '',
                "CodigoPostal": stock.partner_id.zip or '',
                "Colonia": stock.partner_id.street2 or '',
                "Calle": stock.partner_id.street_name or '',
                "Exterior": "600",
                "Interior": "A",
                "Ciudad": stock.partner_id.city_id.name or '',
                "Municipio": "Oaxaca de Juárez",
                "Estado": stock.partner_id.state_id.name or '',
                "Pais": stock.partner_id.country_id.name
            },
            "Movimientos": {
                "Movimiento": move_list
            }
        }

    # ---------------------------
    # Endpoints
    # ---------------------------

    @http.route('/GetDocumentos/', type='json', auth='user', methods=['POST'], csrf=False)
    def get_documentos(self, **kwargs):
        try:
            uid = request.session.uid
            if not uid:
                return {"error": "Usuario no autenticado"}

            today = fields.Datetime.now()
            data = request.jsonrequest
            fecha_inicio, fecha_fin = data.get('fecha_inicio'), data.get('fecha_fin')

            if fecha_inicio and fecha_fin:
                try:
                    # Cambiar el formato para aceptar fecha y hora
                    fecha_inicio_obj = datetime.strptime(fecha_inicio, '%d-%m-%Y %H:%M:%S')
                    fecha_fin_obj = datetime.strptime(fecha_fin, '%d-%m-%Y %H:%M:%S')
                except ValueError:
                    # Si falla, intentar con solo fecha (para backward compatibility)
                    try:
                        fecha_inicio_obj = datetime.strptime(fecha_inicio, '%d-%m-%Y')
                        fecha_fin_obj = datetime.strptime(fecha_fin, '%d-%m-%Y')
                    except ValueError:
                        return {"error": "Formato de fecha inválido. Use DD-MM-YYYY o DD-MM-YYYY HH:MM:SS"}

                # Convertir a formato Odoo manteniendo la hora recibida
                start_date = fecha_inicio_obj.strftime('%Y-%m-%d %H:%M:%S')
                end_date = fecha_fin_obj.strftime('%Y-%m-%d %H:%M:%S')
            else:
                start_date = today.strftime('%Y-%m-%d') + ' 00:00:00'
                end_date = today.strftime('%Y-%m-%d') + ' 23:59:59'

            stocks = request.env['stock.picking'].search([
                ('create_date', '>=', start_date),
                ('create_date', '<=', end_date)
            ])

            documents = [self._build_document_dict(stock) for stock in stocks]

            return {"Documentos": {"Documento": documents}}

        except Exception as e:
            _logger.error("Error en get_documentos: %s", str(e))
            return {"error": str(e)}

    @http.route('/GetDocumentosById/', type='json', auth='user', methods=['POST'], csrf=False)
    def get_documentos_by_id(self, **kwargs):
        try:
            uid = request.session.uid
            if not uid:
                return {"error": "Usuario no autenticado"}

            data = request.jsonrequest
            ids = data.get("ArrayIds")
            if not ids:
                return {"error": "Debe enviar ArrayIds con al menos un ID"}

            stocks = request.env['stock.picking'].search([('id', 'in', ids)])
            documents = [self._build_document_dict(stock) for stock in stocks]

            return {"Documentos": {"Documento": documents}}

        except Exception as e:
            _logger.error("Error en get_documentos_by_id: %s", str(e))
            return {"error": str(e)}
        
    @http.route('/UpdateEstatusDoctos/', type='json', auth='user', methods=['POST'], csrf=False)
    def update_estatus_doctos(self, **kwargs):
        try:
            uid = request.session.uid
            if not uid:
                return {"error": "Usuario no autenticado"}

            data = request.jsonrequest
            ids = data.get("ArrayIds")
            upd = data.get("IdEstatusUPD")

            if not ids:
                return {"error": "Debe enviar ArrayIds con al menos un ID"}

            # 🔎 Validar que upd sea número entero
            try:
                upd = int(upd)
            except (ValueError, TypeError):
                return {"error": "IdEstatusUPD debe ser un número entero"}

            stocks = request.env['stock.picking'].search([('id', 'in', ids)])
            
            for stock in stocks:
                stock.write({'status_contpaqi': upd})
                

            return {"ok": True}

        except Exception as e:
            _logger.error("Error en update_estatus_doctos: %s", str(e))
            return {"error": str(e)}



