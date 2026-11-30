from odoo import api, fields, models

class Feria(models.Model):
    _name = "gob.chajari.feria"
    _description = "Feria"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _inherits = {"event.event": "event_id"}
    _order = "date_begin desc, id desc"

    event_id = fields.Many2one("event.event", required=True, ondelete="cascade", string="Evento")
    name = fields.Char( string="Nombre")
    estado = fields.Selection([
        ("planifica", "Planificada"),
        ("realizada", "Realizada con Normalidad"),
        ("suspendida", "Suspendida por Clima"),
    ], default="planifica", required=True, tracking=True)
    ubicacion = fields.Selection([("estación","Estación"),("rural","Rural"),("club santa rosa","Club Santa Rosa"),
                                  ("termas","Termas"),("1ero de mayo","1ero de Mayo"),("plaza libertad","Plaza Libertad")])
    tipo_feria = fields.Selection([
        ("manualistas", "Feria de Manualistas y Artesanos"),
        ("segunda_mano", "Feria de Segunda Mano y Antigüedades"),
        ("chajari_disena", "Feria Chajarí Diseña"),
    ], required=True)
    observaciones_feria = fields.Text()

    feria_emprendimientos = fields.One2many("gob.chajari.emprendimiento", "feria_id")

    estado_sisa = fields.Selection([
        ("pago", "Pago"), ("exento", "Exento"), ("tiseh", "TISEH"), ("no_pago", "No Pago")
    ], default="no_pago", string="Estado SISA")

    feria_pagos = fields.One2many("gob.chajari.pago", "feria_id")

    currency_id = fields.Many2one("res.currency", related="company_id.currency_id", readonly=True)

    total_pagos = fields.Monetary(compute="_compute_total_pagos", store=True, currency_field="currency_id")

    participacion_ids = fields.One2many(
        comodel_name="gob.chajari.participacion.feria",
        inverse_name="feria_id",
        string="Emprendimientos participantes"
    )

    @api.depends("feria_pagos.monto")
    def _compute_total_pagos(self):
        for rec in self:
            rec.total_pagos = sum(rec.feria_pagos.mapped("monto"))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("event_id"):
                ev = self.env["event.event"].create({
                    "name": vals.get("name") or vals.get("nombre") or "Nueva feria",
                    "date_begin": vals.get("date_begin"),
                    "date_end": vals.get("date_end"),
                })
                vals["event_id"] = ev.id
        return super().create(vals_list)
