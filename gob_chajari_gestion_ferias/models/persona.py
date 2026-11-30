from odoo import fields, models

class Persona(models.Model):
    _inherit = "res.partner"

    name = fields.Char(string="Nombre")
    street = fields.Char(string="Calle")
    observaciones_persona = fields.Text(string="Observaciones")
    dni_frente = fields.Binary(attachment=True)
    dni_dorso = fields.Binary(attachment=True)
    emprendimiento_ids = fields.One2many("gob.chajari.emprendimiento", "persona_id")
