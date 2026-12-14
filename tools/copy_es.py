"""All user-facing Spanish strings and sentence templates. Edit here; no logic lives in this file
beyond choosing a template. No em dashes anywhere in visible text.

Placeholders use str.format names. Prices arrive already formatted ("$22.19").
"""

APP_NAME = "Gas o Menos"
APP_ID = "6845567341"
APP_URL = "https://apps.apple.com/mx/app/gas-o-menos-gasolina-barata/id6845567341"
LOCALE = "es-MX"

FUEL_NAMES = {"regular": "Regular", "premium": "Premium", "diesel": "Diésel"}
FUEL_ORDER = ["regular", "premium", "diesel"]

# state display names (CVE_ENT -> (name shown, short name for the LED cap))
STATES = {
    "01": ("Aguascalientes", "Ags."), "02": ("Baja California", "BC"), "03": ("Baja California Sur", "BCS"),
    "04": ("Campeche", "Camp."), "05": ("Coahuila", "Coah."), "06": ("Colima", "Col."),
    "07": ("Chiapas", "Chis."), "08": ("Chihuahua", "Chih."), "09": ("Ciudad de México", "CDMX"),
    "10": ("Durango", "Dgo."), "11": ("Guanajuato", "Gto."), "12": ("Guerrero", "Gro."),
    "13": ("Hidalgo", "Hgo."), "14": ("Jalisco", "Jal."), "15": ("Estado de México", "Méx."),
    "16": ("Michoacán", "Mich."), "17": ("Morelos", "Mor."), "18": ("Nayarit", "Nay."),
    "19": ("Nuevo León", "NL"), "20": ("Oaxaca", "Oax."), "21": ("Puebla", "Pue."),
    "22": ("Querétaro", "Qro."), "23": ("Quintana Roo", "Q. Roo"), "24": ("San Luis Potosí", "SLP"),
    "25": ("Sinaloa", "Sin."), "26": ("Sonora", "Son."), "27": ("Tabasco", "Tab."),
    "28": ("Tamaulipas", "Tamps."), "29": ("Tlaxcala", "Tlax."), "30": ("Veracruz", "Ver."),
    "31": ("Yucatán", "Yuc."), "32": ("Zacatecas", "Zac."),
}

MONTHS = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

DISCLAIMER = "Precios reportados a la CRE. Confírmalo en la bomba."
UPDATED = "Actualizado: {date}"
NATIONAL_NAME = "México"

NAV_HOME = "Inicio"
NAV_STATES = "Precios por estado"
BREADCRUMB_LABEL = "Ruta de navegación"
CTA_TITLE = "Compara antes de cargar"
CTA_TEXT = "Descarga Gas o Menos gratis en tu iPhone."
DOWNLOAD_SMALL = "Descárgala en la"
DOWNLOAD_BIG = "App Store"
HOW_TO_GET = "Cómo llegar"
HOW_TO_GET_ARIA = "Cómo llegar a {name}"
ROUTE_HEADER = "Ruta"
STATION_HEADER = "Gasolinera"
LEGEND = ["Más barata que el promedio", "Cerca del promedio", "Más cara que el promedio"]
PRICE_PER_L = "{fuel} / L"
AVG_SHORT = "Prom. {price}"
CAP_UNIT = "MXN / L"

HOME_H1 = "Compara precios. Paga <em>menos</em>."
HOME_LEAD = "Encuentra las gasolineras más baratas cerca de ti con datos oficiales de la CRE. Gratis para iPhone."
BENEFITS = [
    ("Sin anuncios", "Consulta el mapa sin interrupciones."),
    ("Sin cuenta", "Abre la app y compara al instante."),
    ("Sin rastreo", "Tus recorridos son privados."),
]
HOME_STATES_H2 = "Precios por estado"
HOME_NATIONAL_LINK = "Ver el resumen nacional de precios"
HOME_TITLE = ["Gasolina barata en México hoy: {price} | Gas o Menos", "Gasolina barata en México hoy: {price}"]
HOME_DESC = ("Compara precios de gasolina en México con datos oficiales de la CRE. "
             "Hoy la Regular más barata cuesta {price} por litro. App gratis para iPhone.")

# ---- national page
NAT_H1 = "Precio de la gasolina en <em>México</em> hoy"
NAT_SUB = "Precios mínimos y promedios nacionales en pesos por litro, con datos de {n} gasolineras."
NAT_COMPARE = "La Regular más barata del país cuesta <span>{min}</span> por litro. El promedio nacional es <span>{avg}</span>."
NAT_TABLE_H2 = "Gasolina Regular por estado"
NAT_TABLE_ARIA = "Precio promedio de gasolina Regular por estado"
NAT_TABLE_COLS = ["Estado", "Regular prom.", "Ver"]
NAT_TITLE = ["Precio de la gasolina en México hoy: {min} | Gas o Menos", "Precio de la gasolina en México: {min}"]
NAT_DESC = ("Precio de la gasolina en los 32 estados de México. Hoy la Regular más barata cuesta {min} y el "
            "promedio nacional es {avg} por litro.")
SEE_STATE = "Ver precios"

# ---- state page
STATE_H1 = "Gasolina más barata en <em>{state}</em> hoy"
STATE_SUB = "Precios mínimos y promedios de {state} en pesos por litro, con datos de {n} gasolineras."
STATE_COMPARE = {
    "cheaper": "La Regular más barata cuesta <span>{min}</span> por litro. El promedio de {state} es <span>{diff} más bajo</span> que el nacional.",
    "pricier": "La Regular más barata cuesta <span>{min}</span> por litro. El promedio de {state} es <span>{diff} más alto</span> que el nacional.",
    "same": "La Regular más barata cuesta <span>{min}</span> por litro. El promedio de {state} es igual al nacional.",
}
STATE_TOP_H2 = "Las 10 gasolineras más baratas en {state}"
STATE_TOP_ARIA = "Gasolineras más baratas de gasolina Regular en {state}"
STATE_CHEAP_MUNI_H2 = "Municipios con la Regular más barata"
STATE_ALL_MUNI_H2 = "Todos los municipios de {state} con precios"
STATE_ALL_MUNI_LEAD = "Promedio de gasolina Regular por municipio. {n} municipios con gasolineras reportadas."
STATE_TITLE = ["Gasolina barata en {state} hoy: {min} | Gas o Menos", "Gasolina barata en {state} hoy: {min}", "Gasolina en {state}: {min}"]
STATE_DESC = ("Precios de gasolina en {state}: la Regular más barata cuesta {min} hoy y el promedio es {avg} "
              "por litro. Compara {n} gasolineras en {m} municipios.")

# ---- municipality page
MUNI_H1 = "Gasolina más barata en <em>{muni}</em> hoy"
MUNI_SUB = {
    "many": "Precios mínimos y promedios de {muni} en pesos por litro, con datos de {n} gasolineras.",
    "few": "Precios mínimos y promedios de {muni} en pesos por litro. Hay {n} gasolineras con precio reportado.",
    "one": "Precios de {muni} en pesos por litro. Hay una sola gasolinera con precio reportado.",
}
MUNI_COMPARE = {
    "cheaper": "La {fuel} más barata cuesta <span>{min}</span> por litro. En promedio, {muni} paga <span>{diff} menos</span> que el promedio de {state}.",
    "pricier": "La {fuel} más barata cuesta <span>{min}</span> por litro. En promedio, {muni} paga <span>{diff} más</span> que el promedio de {state}.",
    "same": "La {fuel} más barata cuesta <span>{min}</span> por litro. El promedio de {muni} es igual al de {state}.",
}
MUNI_TOP_H2 = {"many": "Las 10 gasolineras más baratas", "few": "Las gasolineras más baratas", "one": "La gasolinera con precio reportado"}
MUNI_TABLE_ARIA = "Precios de gasolina {fuel} en {muni}"
MUNI_NEARBY_H2 = "Municipios cercanos"
MUNI_FAQ_H2 = "Preguntas frecuentes"
MUNI_TITLE = [
    "Gasolina barata en {muni}, {short} hoy: {min} | Gas o Menos",
    "Gasolina barata en {muni}, {short} hoy: {min}",
    "Gasolina en {muni}, {short}: {min}",
    "Gasolina en {muni}: {min}",
]
TITLE_MAX = 60
DESC_MAX = 155
MUNI_DESC = [
    "{fuel} más barata en {muni}, {state}: {min} por litro hoy. Promedio {avg}. Compara {n} gasolineras y llega con Google Maps.",
    "{fuel} más barata en {muni}, {state}: {min} por litro hoy. Promedio {avg}. Compara {n} gasolineras.",
    "{fuel} más barata en {muni}: {min} por litro hoy. Promedio {avg}. Compara {n} gasolineras.",
    "{fuel} más barata en {muni}: {min} por litro hoy.",
]

FAQ_CHEAPEST_Q = "¿Dónde está la {fuel} más barata en {muni}?"
FAQ_CHEAPEST_A = {
    "one": "La única gasolinera con precio reportado es {station}, a {min} por litro. Toca “Cómo llegar” para abrir la ruta en Google Maps.",
    "many": "En {station}, a {min} por litro. Toca “Cómo llegar” para abrir la ruta en Google Maps.",
}
FAQ_SAVE_Q = "¿Cuánto ahorro si cargo 40 litros?"
FAQ_SAVE_A = {
    "saves": "Al pagar {min} en lugar de {avg} por litro de {fuel}, ahorras {diff} por litro. En 40 litros son {total}.",
    "none": "Hoy no hay diferencia entre la {fuel} más barata y el promedio de {muni}: ambos están en {min} por litro.",
}
FAQ_SPREAD_Q = "¿Qué tanto cambia el precio entre gasolineras de {muni}?"
FAQ_SAME_A = "Las {n} gasolineras de {muni} cobran {min} por litro de {fuel}. Hoy no hay diferencia entre ellas."
FAQ_SPREAD_A = {
    "wide": "La {fuel} va de {min} a {max} por litro, una diferencia de {diff}. Vale la pena comparar antes de cargar.",
    "narrow": "La {fuel} va de {min} a {max} por litro, una diferencia de solo {diff}. Los precios son muy parecidos.",
}
FAQ_AVG_Q = "¿Cuál es el precio promedio de la gasolina en {muni}?"
FAQ_AVG_A = "Hoy el promedio en {muni} es {parts}."
FAQ_SOURCE_Q = "¿De dónde salen los precios?"
FAQ_SOURCE_A = ("Usamos los datos abiertos de la Comisión Reguladora de Energía (CRE). Las estaciones reportan sus "
                "precios y pueden cambiarlos durante el día.")

SPREAD_WIDE_FROM = 1.0   # pesos per liter between min and max to call the spread wide

# ---- fallbacks and errors
NO_DATA = "n/d"
DUP_HINT = "Estación {n}"

SPREAD_MIN = 0.01   # below this the prices count as identical
STATIC_DESC = {
    "privacidad.html": "Política de privacidad de Gas o Menos: la app no usa cuentas, anuncios ni rastreo y tus recorridos son privados.",
    "soporte.html": "Soporte de Gas o Menos: ayuda, preguntas frecuentes y contacto para la app gratuita de gasolina barata para iPhone.",
}
