import unicodedata

from odoo import api, fields, models


class FeriaEstadisticas(models.TransientModel):
    _name = "gob.chajari.feria.estadisticas"
    _description = "Panel de estadísticas de ferias"

    anio = fields.Integer(
        string="Año",
        required=True,
        default=lambda self: fields.Date.context_today(self).year,
    )
    tipo_feria = fields.Selection(
        [
            ("todas", "Todas las ferias"),
            ("manualistas", "Feria de Manualistas y Artesanos"),
            ("segunda_mano", "Feria de Segunda Mano y Antigüedades"),
            ("chajari_disena", "Feria Chajarí Diseña"),
        ],
        string="Tipo de feria",
        required=True,
        default="todas",
    )
    currency_id = fields.Many2one(
        "res.currency", related="company_id.currency_id", readonly=True
    )
    company_id = fields.Many2one(
        "res.company", default=lambda self: self.env.company, readonly=True
    )

    total_ferias = fields.Integer(compute="_compute_estadisticas")
    ferias_realizadas = fields.Integer(compute="_compute_estadisticas", string="Ferias realizadas")
    ferias_suspendidas = fields.Integer(compute="_compute_estadisticas", string="Ferias suspendidas")
    tasa_realizadas = fields.Float(compute="_compute_estadisticas", string="Tasa de realizadas", digits=(16, 2))
    tasa_suspension = fields.Float(compute="_compute_estadisticas", string="Tasa de suspensión", digits=(16, 2))

    ingresos_sisa = fields.Monetary(compute="_compute_estadisticas", currency_field="currency_id", string="Ingresos SISA")
    ingreso_promedio = fields.Monetary(compute="_compute_estadisticas", currency_field="currency_id", string="Ingreso promedio por feria")

    total_participaciones = fields.Integer(compute="_compute_estadisticas", string="Total de participaciones")
    promedio_feriantes = fields.Float(compute="_compute_estadisticas", string="Promedio de feriantes por feria", digits=(16, 2))
    feriantes_nuevos = fields.Integer(compute="_compute_estadisticas", string="Feriantes nuevos")
    emprendimientos_participantes = fields.Integer(compute="_compute_estadisticas", string="Emprendimientos participantes")

    ubicacion_estacion = fields.Integer(compute="_compute_estadisticas", string="Estación")
    ubicacion_rural = fields.Integer(compute="_compute_estadisticas", string="Rural")
    ubicacion_club_santa_rosa = fields.Integer(compute="_compute_estadisticas", string="Club Santa Rosa")
    ubicacion_termas = fields.Integer(compute="_compute_estadisticas", string="Termas")
    ubicacion_primero_mayo = fields.Integer(compute="_compute_estadisticas", string="1ero de Mayo")
    ubicacion_plaza_libertad = fields.Integer(compute="_compute_estadisticas", string="Plaza Libertad")

    @staticmethod
    def _normalizar(texto):
        texto = (texto or "").strip().lower()
        return "".join(
            caracter
            for caracter in unicodedata.normalize("NFD", texto)
            if unicodedata.category(caracter) != "Mn"
        )

    @api.depends("anio", "tipo_feria")
    def _compute_estadisticas(self):
        Feria = self.env["gob.chajari.feria"]
        Participacion = self.env["gob.chajari.participacion.feria"]
        Pago = self.env["gob.chajari.pago"]
        estados_participacion = ["confirmada", "finalizada"]

        for wizard in self:
            # Inicializar todos los indicadores para evitar valores residuales.
            for campo in (
                "total_ferias", "ferias_realizadas", "ferias_suspendidas",
                "total_participaciones", "feriantes_nuevos",
                "emprendimientos_participantes", "ubicacion_estacion",
                "ubicacion_rural", "ubicacion_club_santa_rosa",
                "ubicacion_termas", "ubicacion_primero_mayo",
                "ubicacion_plaza_libertad",
            ):
                wizard[campo] = 0
            for campo in ("tasa_realizadas", "tasa_suspension", "promedio_feriantes"):
                wizard[campo] = 0.0
            wizard.ingresos_sisa = 0.0
            wizard.ingreso_promedio = 0.0

            if not wizard.anio:
                continue

            inicio = "%04d-01-01 00:00:00" % wizard.anio
            fin = "%04d-01-01 00:00:00" % (wizard.anio + 1)
            dominio = [("date_begin", ">=", inicio), ("date_begin", "<", fin)]
            if wizard.tipo_feria and wizard.tipo_feria != "todas":
                dominio.append(("tipo_feria", "=", wizard.tipo_feria))

            ferias = Feria.search(dominio)
            wizard.total_ferias = len(ferias)
            realizadas = ferias.filtered(lambda feria: feria.estado == "realizada")
            suspendidas = ferias.filtered(lambda feria: feria.estado == "suspendida")
            wizard.ferias_realizadas = len(realizadas)
            wizard.ferias_suspendidas = len(suspendidas)

            if ferias:
                wizard.tasa_realizadas = len(realizadas) * 100.0 / len(ferias)
                wizard.tasa_suspension = len(suspendidas) * 100.0 / len(ferias)

            # Los pagos se imputan al año de la feria, no a fecha_pago.
            pagos_sisa = Pago.search([
                ("feria_id", "in", ferias.ids),
                ("estado_sisa", "=", "Pago"),
            ]) if ferias else Pago.browse()
            wizard.ingresos_sisa = sum(pagos_sisa.mapped("monto"))
            if realizadas:
                wizard.ingreso_promedio = wizard.ingresos_sisa / len(realizadas)

            participaciones = Participacion.search([
                ("feria_id", "in", ferias.ids),
                ("estado", "in", estados_participacion),
            ]) if ferias else Participacion.browse()
            wizard.total_participaciones = len(participaciones)
            emprendimientos_ids = set(participaciones.mapped("emprendimiento_id").ids)
            wizard.emprendimientos_participantes = len(emprendimientos_ids)
            if realizadas:
                wizard.promedio_feriantes = len(participaciones) / len(realizadas)

            # Nuevo = primera participación efectiva histórica del emprendimiento
            # en una feria cuyo date_begin pertenece al año seleccionado.
            primeras_por_emprendimiento = {}
            historial = Participacion.search([
                ("estado", "in", estados_participacion),
                ("feria_id.date_begin", "!=", False),
            ], order="feria_id, id")
            for participacion in historial:
                emprendimiento_id = participacion.emprendimiento_id.id
                fecha_feria = participacion.feria_id.date_begin
                if not emprendimiento_id or not fecha_feria:
                    continue
                fecha_feria = fields.Datetime.to_datetime(fecha_feria)
                anterior = primeras_por_emprendimiento.get(emprendimiento_id)
                if not anterior or fecha_feria < anterior[0]:
                    primeras_por_emprendimiento[emprendimiento_id] = (
                        fecha_feria, participacion.feria_id.tipo_feria
                    )

            wizard.feriantes_nuevos = sum(
                1 for fecha, tipo in primeras_por_emprendimiento.values()
                if fecha.year == wizard.anio
                and (wizard.tipo_feria == "todas" or tipo == wizard.tipo_feria)
            )

            ubicaciones = {
                "estacion": "ubicacion_estacion",
                "rural": "ubicacion_rural",
                "club santa rosa": "ubicacion_club_santa_rosa",
                "termas": "ubicacion_termas",
                "1ero de mayo": "ubicacion_primero_mayo",
                "primero de mayo": "ubicacion_primero_mayo",
                "plaza libertad": "ubicacion_plaza_libertad",
            }
            conteos = {campo: 0 for campo in set(ubicaciones.values())}
            for feria in ferias:
                clave = self._normalizar(feria.ubicacion)
                campo = ubicaciones.get(clave)
                if campo:
                    conteos[campo] += 1
            for campo, cantidad in conteos.items():
                wizard[campo] = cantidad
