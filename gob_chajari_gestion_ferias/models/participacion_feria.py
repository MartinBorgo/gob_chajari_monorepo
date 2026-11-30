from odoo import api, fields, models

class ParticipacionFeria(models.Model):
    _name = "gob.chajari.participacion.feria"
    _description = "Participación de Emprendimientos en Ferias"
    _order = "fecha_participacion desc, id desc"
    _rec_name = "name"

    name = fields.Char(
            string="Participación",
            compute="_compute_name",
            store=True
        )

    emprendimiento_id = fields.Many2one(
            "gob.chajari.emprendimiento",
            string="Emprendimiento",
            required=True,
            ondelete="cascade",
            index=True
        )

    persona_id = fields.Many2one(
        comodel_name="res.partner",
        string="Dueño del emprendimiento",
        related="emprendimiento_id.persona_id",
        store=True,
        readonly=True
    )

    feria_id = fields.Many2one(
            "gob.chajari.feria",
            string="Feria",
            required=True,
            ondelete="restrict",
            index=True
        )

    feria_tipo_feria = fields.Selection(related="feria_id.tipo_feria", store=True, string="Tipo de feria", readonly=True)
    feria_fecha = fields.Datetime(related="feria_id.date_begin", store=True, string="Fecha de feria", readonly=True)

    fecha_participacion = fields.Date(
            string="Fecha de participación",
            default=fields.Date.context_today
        )

    estado = fields.Selection(
            [
                ("pendiente", "Pendiente"),
                ("confirmada", "Participó"),
                ("finalizada", "Participó - Finalizada"),
                ("cancelada", "No participó - Cancelada"),
            ],
            string="Estado de participación",
            default="confirmada",
            required=True
        )

    observaciones = fields.Text(string="Observaciones")

    pago_ids = fields.One2many(
            comodel_name="gob.chajari.pago",
            inverse_name="participacion_id",
            string="Pagos realizados"
        )

    cantidad_pagos = fields.Integer(
            string="Cantidad de pagos",
            compute="_compute_cantidad_pagos"
        )

    @api.depends("emprendimiento_id", "feria_id")
    def _compute_name(self):
        for record in self:
            record.name = "%s - %s" % (
                record.emprendimiento_id.name or "",
                record.feria_id.display_name or ""
            )

        _sql_constraints = [
            (
                "emprendimiento_feria_unique",
                "unique(emprendimiento_id, feria_id)",
                "Este emprendimiento ya está registrado en esta feria."
            ),
        ]

    @api.depends("pago_ids")
    def _compute_cantidad_pagos(self):
        for record in self:
            record.cantidad_pagos = len(record.pago_ids)

        _sql_constraints = [
            (
                "emprendimiento_feria_unique",
                "unique(emprendimiento_id, feria_id)",
                "Este emprendimiento ya está registrado en esta feria."
            ),
        ]