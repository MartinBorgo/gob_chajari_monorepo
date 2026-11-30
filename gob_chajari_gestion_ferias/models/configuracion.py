from odoo import models, fields


class ConfiguracionFerias(models.TransientModel):
    _inherit = "res.config.settings"

    taza_sisa = fields.Float(
        string="Tasa SISA",
        config_parameter="gob_chajari_gestion_ferias.taza_sisa"
    )

    def set_values(self):
        super().set_values()

        valor = self.taza_sisa

        self.env["gob.chajari.pago"].sudo().search([]).write({
            "taza_sisa": valor
        })