{
    "name": "Gestión de Ferias - Municipalidad de Chajarí",
    "version": "19.0.1.0.0",
    "depends": ["base", "mail", "event", "calendar"],
    "data": ["security/feria_security.xml",
             "security/ir.model.access.csv",
             #Vistasç
             'views/participacion_feria_views.xml',
             "views/feria_views.xml",
             "views/estadisticas_views.xml",],
    "installable": True,
    "application": True,
    "license": "LGPL-3",
}
