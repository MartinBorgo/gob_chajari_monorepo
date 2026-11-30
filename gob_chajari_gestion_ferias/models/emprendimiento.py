from odoo import fields, models, api


class Emprendimiento(models.Model):
    _name = "gob.chajari.emprendimiento"
    _description = "Emprendimiento"

    name = fields.Char(string="Nombre")
    categoria = fields.Char(string="Categoría")
    fecha_incorporacion = fields.Date(string="Fecha de incorporación")
    telefono = fields.Char(string="Teléfono")
    descripcion = fields.Text(string="Descripción")
    feriante_nuevo = fields.Boolean(string="Feriante Nuevo")
    observaciones_emp = fields.Text(string="Observaciones")

    persona_id = fields.Many2one(
        "res.partner",
        string="Persona"
    )

    # Feria principal o actual (se conserva el campo existente)

    feria_id = fields.Many2one(
        "gob.chajari.feria",
        string="Feria principal o actual",
        ondelete="set null"
    )

    # Pagos realizados por este emprendimiento
    pago_ids = fields.One2many(
        "gob.chajari.pago",
        "emprendimiento_id",
        string="Pagos realizados"
    )

    participacion_ids = fields.One2many(
        comodel_name="gob.chajari.participacion.feria",
        inverse_name="emprendimiento_id",
        string="Participaciones en ferias"
    )

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)

        for record in records:
            if record.feria_id:
                self.env["gob.chajari.participacion.feria"].create({
                    "emprendimiento_id": record.id,
                    "feria_id": record.feria_id.id,
                })

        return records

    def write(self, vals):
        result = super().write(vals)

        if "feria_id" in vals:
            for record in self:
                if record.feria_id:
                    participacion = self.env[
                        "gob.chajari.participacion.feria"
                    ].search([
                        ("emprendimiento_id", "=", record.id),
                        ("feria_id", "=", record.feria_id.id)
                    ], limit=1)

                    if not participacion:
                        self.env["gob.chajari.participacion.feria"].create({
                            "emprendimiento_id": record.id,
                            "feria_id": record.feria_id.id,
                        })

        return result