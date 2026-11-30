from odoo import fields, models, api

class Pago(models.Model):
    _name = "gob.chajari.pago"
    _description = "Pago de feria"
    _order = "fecha_pago desc, id desc"

    monto = fields.Monetary(currency_field="currency_id", required=True)
    currency_id = fields.Many2one("res.currency", default=lambda self: self.env.company.currency_id)
    fecha_pago = fields.Date(default=fields.Date.context_today)
    observacion_pago = fields.Text(string="Observacion")
    partner_id = fields.Many2one("res.partner", string="Persona", ondelete="restrict")
    feria_id = fields.Many2one("gob.chajari.feria", string="Feria", required=True, ondelete="cascade")
    feria_tipo_feria = fields.Selection(related="feria_id.tipo_feria", store=True, string="Tipo de feria", readonly=True)
    feria_fecha = fields.Datetime(related="feria_id.date_begin", store=True, string="Fecha de feria", readonly=True)
    estado_sisa = fields.Selection([
        ("Pago", "Pago"),
        ("exento", "Exento"),
        ("TISEH", "TISEH"),("no pago","No Pago")])

    taza_sisa = fields.Float(
        string="Tasa SISA",
        readonly=True
    )

    participacion_id = fields.Many2one(
        comodel_name="gob.chajari.participacion.feria",
        string="Participación en feria",
        ondelete="restrict",
        index=True
    )

    emprendimiento_id = fields.Many2one(
        "gob.chajari.emprendimiento",
        string="Emprendimiento",
        ondelete="restrict"
    )



    @api.depends()
    def _compute_taza_sisa(self):
        valor = float(
            self.env["ir.config_parameter"].sudo().get_param(
                "gob_chajari_gestion_ferias.taza_sisa", default=0.0
            )
        )

        for pago in self:
            pago.taza_sisa = valor

    @api.model_create_multi
    def create(self, vals_list):
        valor = float(
            self.env["ir.config_parameter"].sudo().get_param(
                "gob_chajari_gestion_ferias.taza_sisa", default=0.0
            )
        )

        for vals in vals_list:
            vals["taza_sisa"] = valor

        return super().create(vals_list)

