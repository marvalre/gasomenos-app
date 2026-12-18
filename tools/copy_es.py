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

# ---- footer and cross links
FOOT_LABEL = "Más en Gas o Menos"
FOOT_GUIDES = "Guías"
HOME_FUELS_H2 = "Precio por combustible"
HOME_GUIDES_H2 = "Guías"
NAT_FUELS_H2 = "Precio por tipo de combustible"
NAT_GUIDES_H2 = "Guías para ahorrar"

# ---- national fuel pages (/gasolina/regular/, /premium/, /diesel/)
# art: article; noun: how the fuel is named in a sentence; cheap: "barata"/"barato"
FUEL_PAGES = {
    "regular": {"slug": "regular", "label": "Regular (Magna)", "crumb": "Regular",
                "art": "la", "Art": "La", "noun": "gasolina Regular", "cheap": "barata",
                "h1": "Precio de la gasolina <em>Regular</em> (Magna) hoy en México",
                "title": ["Precio de la gasolina Regular (Magna) hoy en México", "Precio de la gasolina Regular hoy en México"]},
    "premium": {"slug": "premium", "label": "Premium", "crumb": "Premium",
                "art": "la", "Art": "La", "noun": "gasolina Premium", "cheap": "barata",
                "h1": "Precio de la gasolina <em>Premium</em> hoy en México",
                "title": ["Precio de la gasolina Premium hoy en México | Gas o Menos", "Precio de la gasolina Premium hoy en México"]},
    "diesel": {"slug": "diesel", "label": "Diésel", "crumb": "Diésel",
               "art": "el", "Art": "El", "noun": "diésel", "cheap": "barato",
               "h1": "Precio del <em>diésel</em> hoy en México",
               "title": ["Precio del diésel hoy en México | Gas o Menos", "Precio del diésel hoy en México"]},
}
FUEL_SUB = "Mínimo y promedio nacional en pesos por litro, con {n} gasolineras que reportan {noun}."
FUEL_COMPARE = "{Art} {noun} más {cheap} del país cuesta <span>{min}</span> por litro. El promedio nacional es <span>{avg}</span>."
FUEL_TABLE_H2 = "Precio de {art} {noun} por estado"
FUEL_TABLE_ARIA = "Precio promedio y mínimo de {art} {noun} por estado"
FUEL_TABLE_COLS = ["Estado", "Promedio", "Mínimo", "Ver"]
FUEL_TOP_H2 = "Las 10 gasolineras más baratas del país para {art} {noun}"
FUEL_TOP_ARIA = "Gasolineras más baratas del país para {art} {noun}"
FUEL_OTHERS_H2 = "Otros combustibles y guías"
FUEL_DESC = [
    "Precio de {art} {noun} hoy en México: la más {cheap} cuesta {min} por litro y el promedio nacional es {avg}. Ranking por estado y 10 gasolineras.",
    "Precio de {art} {noun} hoy: la más {cheap} cuesta {min} por litro y el promedio nacional es {avg}. Ranking por estado.",
    "{Art} {noun} más {cheap} cuesta {min} por litro hoy. Promedio nacional {avg}.",
]
FUEL_FAQ_PRICE_Q = "¿Cuánto cuesta hoy el litro de {noun} en México?"
FUEL_FAQ_PRICE_A = "El promedio nacional es {avg} por litro y el precio más bajo reportado es {min}, según {n} gasolineras con precio de {noun}."
FUEL_FAQ_STATE_Q = "¿En qué estado es más {cheap} {art} {noun}?"
FUEL_FAQ_STATE_A = "Hoy {state} tiene el promedio más bajo, con {low} por litro. El más alto es el de {state_hi}, con {high} por litro."
FUEL_FAQ_SAVE_Q = "¿Cuánto ahorro si cargo 40 litros?"
FUEL_FAQ_SAVE_A = {
    "saves": "Al pagar {min} en lugar de {avg} por litro, ahorras {diff} por litro. En 40 litros son {total}. La gasolinera más barata del país puede no quedarte cerca, así que compara también en tu municipio.",
    "none": "Hoy no hay diferencia entre el precio más bajo y el promedio nacional: ambos están en {min} por litro.",
}

# ---- guides
GUIDES_INDEX_TITLE = ["Guías de gasolina en México | Gas o Menos", "Guías de gasolina en México"]
GUIDES_INDEX_DESC = ("Guías cortas y honestas para ahorrar en gasolina en México: cómo cargar, Regular o Premium, "
                     "de dónde salen los precios y cuánto cuesta llenar el tanque.")
GUIDES_INDEX_H1 = "Guías para pagar <em>menos</em> por tu gasolina"
GUIDES_INDEX_LEAD = "Lecturas cortas, sin rodeos, con datos de precios del día."
GUIDES_CRUMB = "Guías"
GUIDE_READ = "Leer guía"
GUIDE_FAQ_H2 = "Preguntas frecuentes"

GUIDES = {
    "ahorrar": {
        "slug": "como-ahorrar-gasolina", "short": "Cómo ahorrar gasolina",
        "blurb": "Hábitos al manejar, cuidados del auto y cómo comparar precios antes de cargar.",
        "title": ["Cómo ahorrar gasolina: consejos y comparar precios", "Cómo ahorrar gasolina: consejos prácticos"],
        "desc": "Consejos prácticos para gastar menos gasolina al manejar y al cargar, con un ejemplo real de ahorro comparando precios en México hoy.",
        "h1": "Cómo <em>ahorrar</em> gasolina",
        "lead": "Pequeños hábitos que se notan en el gasto del mes, sin trucos ni promesas exageradas.",
        "sections": [
            ("Maneja con suavidad",
             ["Acelerar y frenar de golpe gasta más combustible que avanzar con calma. Mira lejos, anticipa el tráfico y suelta el acelerador antes de frenar. En carretera, una velocidad constante suele rendir más que subir y bajar el ritmo.",
              "Si vas a esperar varios minutos detenido, apagar el motor evita quemar gasolina sin avanzar."]),
            ("Cuida tu auto",
             ["Las llantas con poca presión aumentan la resistencia y, con ella, el consumo. Revisa la presión que indica el fabricante (está en el manual o en una etiqueta en la puerta). Mantén al día la afinación y no cargues peso que no necesitas en la cajuela."]),
            ("Planea tus cargas",
             ["Junta tus pendientes en un solo recorrido en lugar de hacer varios viajes cortos con el motor frío. Carga en una gasolinera que te quede de paso: dar una vuelta larga para ahorrar unos centavos puede costarte más en combustible del que ahorras."]),
            ("Compara precios antes de cargar",
             ["El precio por litro cambia de una gasolinera a otra, incluso dentro de la misma ciudad. Hoy, con datos del {date}, la gasolina Regular más barata del país cuesta {reg_min} por litro y el promedio nacional es {reg_avg}. La diferencia es de {save_l} por litro: en una carga de 40 litros son {save40}.",
              "Ese es un ejemplo nacional. Lo que importa es la diferencia entre las gasolineras que tienes cerca, y eso lo ves en la página de tu municipio o en la app. Mira también el <a href=\"{u_regular}\">precio nacional de la Regular</a>."]),
        ],
        "faq": [
            ("¿Conviene desviarme para cargar más barato?",
             "Solo si el ahorro supera lo que gastas en el desvío. Multiplica la diferencia por litro por los litros que vas a cargar y compárala con el combustible extra del trayecto. Con la diferencia de hoy en Regular, 40 litros ahorran {save40}."),
            ("¿Usar gasolina Premium hace que rinda más?",
             "No necesariamente. Si el fabricante de tu auto no la pide, pagar más por Premium no tiene un beneficio comprobado para ti. Revisa la guía de Magna o Premium."),
            ("¿Cada cuánto debo comparar precios?",
             "Antes de cargar. Las estaciones pueden cambiar su precio en cualquier momento, así que lo ideal es mirar el precio del día y confirmarlo en la bomba."),
        ],
    },
    "premium": {
        "slug": "magna-o-premium", "short": "Magna o Premium",
        "blurb": "Qué cambia entre Regular y Premium, y cuándo vale la pena pagar la diferencia.",
        "title": ["Magna o Premium: diferencias y cuándo conviene", "Magna o Premium: cuál conviene"],
        "desc": "Qué diferencia hay entre gasolina Magna (Regular) y Premium, cuándo conviene usar Premium y cuánto cuesta hoy la diferencia en México.",
        "h1": "Magna o Premium: <em>cuál</em> te conviene",
        "lead": "La respuesta corta: la que pide el fabricante de tu auto.",
        "sections": [
            ("¿Qué las diferencia?",
             ["La Regular (conocida como Magna) y la Premium se distinguen sobre todo por el octanaje. El octanaje mide qué tanto resiste el combustible a encenderse antes de tiempo dentro del motor. La Premium tiene un octanaje mayor.",
              "Un octanaje mayor no significa que la gasolina tenga más energía ni que el auto vaya a rendir más por sí mismo. Sirve para motores que fueron diseñados para aprovecharlo."]),
            ("¿Cuándo tiene sentido la Premium?",
             ["Cuando el fabricante de tu auto la recomienda o la exige. Lo encuentras en el manual del propietario o en la tapa del tanque. Muchos motores de alto desempeño o con turbo están en ese caso.",
              "Si tu manual solo pide Regular, pagar Premium no te da un beneficio comprobado. Es dinero que puedes ahorrar."]),
            ("Cómo decidir en tres pasos",
             ["Primero, revisa el manual o la tapa del tanque para ver qué combustible indica el fabricante. Segundo, si indica Regular, carga Regular y ahorra la diferencia. Tercero, si indica Premium, cárgala y compara entre gasolineras, porque el precio también cambia de una estación a otra. Si tienes dudas, pregunta en la agencia de tu marca."]),
            ("Cuánto cuesta la diferencia hoy",
             ["Con datos del {date}, el promedio nacional de la Premium es {prem_avg} por litro y el de la Regular es {reg_avg}. La Premium cuesta {gap} más por litro, es decir {gap40} más en una carga de 40 litros.",
              "Consulta los precios del día de la <a href=\"{u_regular}\">gasolina Regular</a> y de la <a href=\"{u_premium}\">gasolina Premium</a>. También puedes comparar gasolineras cercanas en la app."]),
        ],
        "faq": [
            ("¿Qué pasa si uso Regular en un auto que pide Premium?",
             "Depende del motor. Algunos ajustan su funcionamiento y pierden algo de desempeño, otros no están pensados para eso. Revisa el manual y sigue lo que indique el fabricante."),
            ("¿La Premium es mejor para el motor?",
             "Solo si el motor está diseñado para ella. En un auto que pide Regular no hay una ventaja comprobada por usar Premium."),
            ("¿Cuánto más cara es la Premium?",
             "Hoy, en promedio nacional, {gap} por litro más que la Regular, o {gap40} más por 40 litros."),
        ],
    },
    "precios": {
        "slug": "de-donde-salen-los-precios", "short": "De dónde salen los precios",
        "blurb": "Quién publica los precios, cada cuánto se actualizan y por qué confirmarlos en la bomba.",
        "title": ["¿De dónde salen los precios de la gasolina?", "De dónde salen los precios de la gasolina"],
        "desc": "Los precios de gasolina vienen de lo que las estaciones reportan al regulador de energía (CRE). Cómo se actualizan y por qué confirmarlos en la bomba.",
        "h1": "¿De dónde salen los <em>precios</em> de la gasolina?",
        "lead": "Una explicación sencilla de los datos que usamos y de sus límites.",
        "sections": [
            ("Quién los publica",
             ["Los precios que ves aquí son los que cada gasolinera reporta al regulador de energía de México, la Comisión Reguladora de Energía (CRE). El regulador publica esos datos como información abierta, y los publica todos los días.",
              "Gas o Menos no pone ni cambia los precios, y no es una página del gobierno: toma la publicación de la CRE y la ordena para que sea fácil comparar."]),
            ("Qué hacemos con los datos",
             ["En la actualización del {date} había precios de {n} gasolineras. Ubicamos cada una en su municipio con sus coordenadas, calculamos mínimos y promedios, y descartamos {dropped} precios que parecen errores de captura, por ejemplo cifras imposibles para un litro de combustible.",
              "Este sitio se reconstruye cada día con la publicación más reciente."]),
            ("Por qué confirmar en la bomba",
             ["Aunque los datos se publican a diario, una gasolinera puede cambiar su precio durante el día, y puede haber un retraso entre el cambio y el reporte. También pueden existir errores de captura que no detectamos.",
              "Por eso conviene tomar el precio del sitio o de la app como una guía para decidir a dónde ir, y confirmar el precio final en la pantalla de la bomba antes de cargar. Para ver cifras del día, empieza por el <a href=\"{u_nacional}\">resumen nacional</a>."]),
        ],
        "faq": [
            ("¿Cada cuánto se actualizan los precios?",
             "La CRE publica los datos a diario y este sitio se reconstruye cada día con esa publicación. Una gasolinera puede cambiar su precio entre una publicación y otra."),
            ("¿Por qué el precio de la bomba es distinto al del sitio?",
             "Porque la estación pudo cambiar su precio después de reportarlo, o porque hubo un error de captura. El precio válido es el que muestra la bomba."),
            ("¿Gas o Menos es una página oficial?",
             "No. Usamos datos abiertos de la CRE, pero somos una app y un sitio independientes."),
        ],
    },
    "tanque": {
        "slug": "cuanto-cuesta-llenar-el-tanque", "short": "Cuánto cuesta llenar el tanque",
        "blurb": "Tabla de costo por tamaño de tanque con el precio promedio nacional de hoy.",
        "title": ["¿Cuánto cuesta llenar el tanque? Tabla por litros", "¿Cuánto cuesta llenar el tanque?"],
        "desc": "Cuánto cuesta llenar un tanque de 35, 45, 55 o 70 litros con Regular, Premium o diésel, calculado con el precio promedio nacional de hoy.",
        "h1": "¿Cuánto cuesta <em>llenar</em> el tanque?",
        "lead": "Una cuenta sencilla: litros por precio. Aquí la tienes ya hecha con el promedio nacional de hoy.",
        "sections": [
            ("La cuenta",
             ["El costo de llenar el tanque es la capacidad en litros multiplicada por el precio por litro. La capacidad de tu auto viene en el manual. Estos son tamaños comunes, con el precio promedio nacional del {date}: Regular {reg_avg}, Premium {prem_avg} y diésel {die_avg} por litro."]),
            ("Tabla por tamaño de tanque",
             ["{table}",
              "Son cifras de un tanque completamente vacío; casi nunca llegas con el tanque en cero, así que lo normal es pagar menos."]),
            ("Qué cambia el total",
             ["Cada combustible tiene su propio precio: con un tanque de 45 litros, la Premium cuesta {prem_avg45} y la Regular {reg_avg45} al promedio de hoy. Los precios se mueven de un día a otro, así que esta tabla es una referencia del {date}, no una cifra fija. Si manejas un auto de diésel, usa la columna de diésel; si tu manual pide Premium, la de Premium."]),
            ("Cómo pagar menos",
             ["Si cargas Regular al precio más bajo del país ({reg_min} por litro), un tanque de 45 litros costaría {reg_min45}, contra {reg_avg45} al precio promedio. La gasolinera más barata del país puede no quedarte cerca, así que compara las de tu municipio. Mira el <a href=\"{u_regular}\">precio de la Regular</a>, el de la <a href=\"{u_premium}\">Premium</a> y el del <a href=\"{u_diesel}\">diésel</a> para ver el detalle por estado."]),
        ],
        "faq": [
            ("¿Cómo calculo cuánto cuesta llenar mi tanque?",
             "Multiplica los litros de capacidad de tu tanque por el precio por litro. Por ejemplo, 45 litros de Regular al promedio de hoy ({reg_avg}) cuestan {reg_avg45}."),
            ("¿Cuál combustible sale más caro por tanque?",
             "Con los promedios de hoy, un tanque de 45 litros cuesta {reg_avg45} con Regular, {prem_avg45} con Premium y {die_avg45} con diésel. Usa siempre el combustible que indica tu fabricante."),
            ("¿Dónde veo la capacidad del tanque de mi auto?",
             "En el manual del propietario o en la ficha técnica del fabricante."),
            ("¿Por qué pago menos que la tabla?",
             "Porque la tabla supone un tanque vacío y el precio promedio nacional. Si cargas lo que te falta, o en una gasolinera más barata, pagas menos."),
        ],
    },
}
GUIDE_ORDER = ["ahorrar", "premium", "precios", "tanque"]
TANK_SIZES = [35, 45, 55, 70]
TANK_COLS = ["Tanque", "Regular", "Premium", "Diésel"]
TANK_ROW = "{l} litros"
TANK_TABLE_ARIA = "Costo de llenar el tanque por tamaño y combustible"
