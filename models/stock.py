# -*- coding: utf-8 -*-
from odoo import api, fields, models,  _

class Picking(models.Model):
    _inherit = "stock.picking"

    code_contpaqi = fields.Char(string="Código contpaqi", help="Atributo para especificar el código del concepto base de ContPAQi que se procesará en la llamada. Listado de Conceptos")
    status_contpaqi = fields.Integer(string="IdEstatus", help=" " \
    "IdEstatus 0: Nuevo Documento " \
    "IdEstatus 1: Documento Procesado con éxito en ContPAQi." \
    "IdEstatus 2: Documento Modificado en Odoo (Requiere re-sincronizar) " \
    "IdEstatus 3: Documento Eliminado en Odoo (Requiere re-sincronizar) " \
    "IdEstatus 4: Documento Con Error al procesar llamada (Requiere re-sincronizar)")
    ctexte01_contpaqi = fields.Char(string="CTextoE01", help="Atributo Opcional para que contiene el valor del texto extra 01 del  documento en ContPAQi.")
    ctexte02_contpaqi = fields.Char(string="CTextoE02", help="Atributo Opcional para que contiene el valor del texto extra 02 del  documento en ContPAQi.")
    ctexte03_contpaqi = fields.Char(string="CTextoE03", help="Atributo Opcional para que contiene el valor del texto extra 03 del  documento en ContPAQi.")

class Picking(models.Model):
    _inherit = "stock.picking.type"

    code_contpaqi = fields.Char(string="Código contpaqi", help="Atributo obligatorio que contiene el código del Almacén a Afectar")

class StockMove(models.Model):
    _inherit = "stock.move"

    warehouse_contpaqi =fields.Char(string="Almacen01 contpaqi", help="Atributo obligatorio que contiene el código del Almacén a Afectar. ")
    warehouse2_contpaqi =fields.Char(string="Almacen02 contpaqi", help="Atributo opcional que contiene el código del almacén02 a afectar, este Atributo es obligatorio cuando el Concepto del documento  (Ver tabla Conceptos Documentos) Sea Traspaso de almacén, en  este nodo se especifica el almacén de entrada de los  movimientos.")

    classification01 = fields.Char(string="Clasificacion01", help="Atributo opcional que contiene la clave de la clasificación 01 del producto")
    classification02 = fields.Char(string="Clasificacion02", help="Atributo opcional que contiene la clave de la clasificación 01 del producto")
    classification03 = fields.Char(string="Clasificacion03", help="Atributo opcional que contiene la clave de la clasificación 01 del  Producto.")
              
              