"""Historical regional defaults on the English Win95 OSR2.5 ANSI installation.

These are formatting conventions, not translations or installed host locales.
Order follows the Regional Settings list. Month tables start in January,
weekdays on Monday. Currency format numbers index the classic pattern lists.
"""
from typing import NamedTuple


class Names(NamedTuple):
    months: tuple[str, ...]
    short_months: tuple[str, ...]
    weekdays: tuple[str, ...]
    short_weekdays: tuple[str, ...]


class Locale(NamedTuple):
    lcid: int
    names: Names
    measurement: str
    list_separator: str
    decimal: str
    grouping: str
    currency: str
    position: int
    negative: int
    currency_decimal: str
    currency_grouping: str
    currency_digits: int
    time_separator: str
    am: str
    pm: str
    date_separator: str
    time_style: tuple[str, ...]
    short_date: tuple[str, ...]
    long_date: tuple[str, ...]


_NAMES_0436 = Names(
    ('Januarie', 'Februarie', 'Maart', 'April', 'Mei', 'Junie', 'Julie', 'Augustus', 'September', 'Oktober', 'November', 'Desember'),
    ('Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Aug', 'Sep', 'Okt', 'Nov', 'Des'),
    ('Maandag', 'Dinsdag', 'Woensdag', 'Donderdag', 'Vrydag', 'Saterdag', 'Sondag'),
    ('Maan', 'Dins', 'Woen', 'Dond', 'Vry', 'Sat', 'Son'),
)

_NAMES_042D = Names(
    ('urtarrila', 'otsaila', 'martxoa', 'apirila', 'maiatza', 'ekaina', 'uztaila', 'abuztua', 'iraila', 'urria', 'azaroa', 'abendua'),
    ('urt.', 'ots.', 'mar.', 'apr.', 'mai.', 'eka.', 'uzt.', 'abu.', 'ira.', 'urr.', 'aza.', 'abe.'),
    ('Astelehena', 'Asteartea', 'Asteazkena', 'Osteguna', 'Ostirala', 'Larunbata', 'Igandea'),
    ('Al.', 'As.', 'Az.', 'Og.', 'Or.', 'Lr.', 'Ig.'),
)

_NAMES_0403 = Names(
    ('gener', 'febrer', 'març', 'abril', 'maig', 'juny', 'juliol', 'agost', 'setembre', 'octubre', 'novembre', 'desembre'),
    ('gen.', 'feb.', 'març', 'abr.', 'maig', 'juny', 'jul.', 'ag.', 'set.', 'oct.', 'nov.', 'des.'),
    ('dilluns', 'dimarts', 'dimecres', 'dijous', 'divendres', 'dissabte', 'diumenge'),
    ('dl.', 'dt.', 'dc.', 'dj.', 'dv.', 'ds.', 'dg.'),
)

_NAMES_0406 = Names(
    ('januar', 'februar', 'marts', 'april', 'maj', 'juni', 'juli', 'august', 'september', 'oktober', 'november', 'december'),
    ('jan', 'feb', 'mar', 'apr', 'maj', 'jun', 'jul', 'aug', 'sep', 'okt', 'nov', 'dec'),
    ('mandag', 'tirsdag', 'onsdag', 'torsdag', 'fredag', 'lørdag', 'søndag'),
    ('ma', 'ti', 'on', 'to', 'fr', 'lø', 'sø'),
)

_NAMES_0813 = Names(
    ('januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december'),
    ('jan', 'feb', 'mrt', 'apr', 'mei', 'jun', 'jul', 'aug', 'sep', 'okt', 'nov', 'dec'),
    ('maandag', 'dinsdag', 'woensdag', 'donderdag', 'vrijdag', 'zaterdag', 'zondag'),
    ('ma', 'di', 'wo', 'do', 'vr', 'za', 'zo'),
)

_NAMES_0C09 = Names(
    ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'),
    ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'),
    ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'),
    ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'),
)

_NAMES_040B = Names(
    ('tammikuu', 'helmikuu', 'maaliskuu', 'huhtikuu', 'toukokuu', 'kesäkuu', 'heinäkuu', 'elokuu', 'syyskuu', 'lokakuu', 'marraskuu', 'joulukuu'),
    ('tammi', 'helmi', 'maalis', 'huhti', 'touko', 'kesä', 'heinä', 'elo', 'syys', 'loka', 'marras', 'joulu'),
    ('maanantai', 'tiistai', 'keskiviikko', 'torstai', 'perjantai', 'lauantai', 'sunnuntai'),
    ('ma', 'ti', 'ke', 'to', 'pe', 'la', 'su'),
)

_NAMES_080C = Names(
    ('janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'),
    ('janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'),
    ('lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche'),
    ('lun.', 'mar.', 'mer.', 'jeu.', 'ven.', 'sam.', 'dim.'),
)

_NAMES_0C07 = Names(
    ('Jänner', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'),
    ('Jän', 'Feb', 'Mär', 'Apr', 'Mai', 'Jun', 'Jul', 'Aug', 'Sep', 'Okt', 'Nov', 'Dez'),
    ('Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'),
    ('Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'),
)

_NAMES_1407 = Names(
    ('Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September', 'Oktober', 'November', 'Dezember'),
    ('Jan', 'Feb', 'Mrz', 'Apr', 'Mai', 'Jun', 'Jul', 'Aug', 'Sep', 'Okt', 'Nov', 'Dez'),
    ('Montag', 'Dienstag', 'Mittwoch', 'Donnerstag', 'Freitag', 'Samstag', 'Sonntag'),
    ('Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'),
)

_NAMES_040F = Names(
    ('janúar', 'febrúar', 'mars', 'apríl', 'maí', 'júní', 'júlí', 'ágúst', 'september', 'október', 'nóvember', 'desember'),
    ('jan.', 'feb.', 'mar.', 'apr.', 'maí', 'jún.', 'júl.', 'ágú.', 'sep.', 'okt.', 'nóv.', 'des.'),
    ('mánudagur', 'þriðjudagur', 'miðvikudagur', 'fimmtudagur', 'föstudagur', 'laugardagur', 'sunnudagur'),
    ('mán.', 'þri.', 'mið.', 'fim.', 'fös.', 'lau.', 'sun.'),
)

_NAMES_0421 = Names(
    ('Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'Nopember', 'Desember'),
    ('Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agust', 'Sep', 'Okt', 'Nop', 'Des'),
    ('Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu'),
    ('Sen', 'Sel', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu'),
)

_NAMES_0410 = Names(
    ('gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'),
    ('gen', 'feb', 'mar', 'apr', 'mag', 'giu', 'lug', 'ago', 'set', 'ott', 'nov', 'dic'),
    ('lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica'),
    ('lun', 'mar', 'mer', 'gio', 'ven', 'sab', 'dom'),
)

_NAMES_0810 = Names(
    ('gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre', 'dicembre'),
    ('gen', 'feb', 'mar', 'apr', 'mag', 'gio', 'lug', 'ago', 'set', 'ott', 'nov', 'dic'),
    ('lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato', 'domenica'),
    ('lun', 'mar', 'mer', 'gio', 'ven', 'sab', 'dom'),
)

_NAMES_0414 = Names(
    ('januar', 'februar', 'mars', 'april', 'mai', 'juni', 'juli', 'august', 'september', 'oktober', 'november', 'desember'),
    ('jan', 'feb', 'mar', 'apr', 'mai', 'jun', 'jul', 'aug', 'sep', 'okt', 'nov', 'des'),
    ('mandag', 'tirsdag', 'onsdag', 'torsdag', 'fredag', 'lørdag', 'søndag'),
    ('ma', 'ti', 'on', 'to', 'fr', 'lø', 'sø'),
)

_NAMES_0814 = Names(
    ('januar', 'februar', 'mars', 'april', 'mai', 'juni', 'juli', 'august', 'september', 'oktober', 'november', 'desember'),
    ('jan', 'feb', 'mar', 'apr', 'mai', 'jun', 'jul', 'aug', 'sep', 'okt', 'nov', 'des'),
    ('måndag', 'tysdag', 'onsdag', 'torsdag', 'fredag', 'laurdag', 'sundag'),
    ('må', 'ty', 'on', 'to', 'fr', 'lau', 'su'),
)

_NAMES_0416 = Names(
    ('Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho', 'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'),
    ('Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'),
    ('Segunda-feira', 'Terça-feira', 'Quarta-feira', 'Quinta-feira', 'Sexta-feira', 'Sábado', 'Domingo'),
    ('Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb', 'Dom'),
)

_NAMES_2C0A = Names(
    ('Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'),
    ('Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'),
    ('Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'),
    ('Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom'),
)

_NAMES_0C0A = Names(
    ('enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'),
    ('ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'),
    ('lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo'),
    ('lun', 'mar', 'mié', 'jue', 'vie', 'sáb', 'dom'),
)

_NAMES_041D = Names(
    ('januari', 'februari', 'mars', 'april', 'maj', 'juni', 'juli', 'augusti', 'september', 'oktober', 'november', 'december'),
    ('jan', 'feb', 'mar', 'apr', 'maj', 'jun', 'jul', 'aug', 'sep', 'okt', 'nov', 'dec'),
    ('måndag', 'tisdag', 'onsdag', 'torsdag', 'fredag', 'lördag', 'söndag'),
    ('må', 'ti', 'on', 'to', 'fr', 'lö', 'sö'),
)

LOCALES = {
    'Afrikaans': Locale(
        0x0436, _NAMES_0436, 'Metric', ',', '.', ',', 'R', 2, 2, '.', ',', 2, ':', '', 'nm', '/',
        ('hh:mm:ss', 'h:mm:ss'),
        ('yy/MM/dd',),
        ('dd MMMM yyyy',),
    ),
    'Basque': Locale(
        0x042D, _NAMES_042D, 'Metric', ';', ',', '.', 'pta.', 3, 8, ',', '.', 0, ':', '', '', '/',
        ('HH:mm:ss',),
        ('yy/MM/dd',),
        ("dddd, yyyy.'eko' MMMM'k 'd",),
    ),
    'Catalan': Locale(
        0x0403, _NAMES_0403, 'Metric', ';', ',', '.', 'PTA', 3, 8, ',', '.', 0, ':', '', '', '/',
        ('HH:mm:ss',),
        ('dd/MM/yy',),
        ("dddd, d' / 'MMMM' / 'yyyy",),
    ),
    'Danish': Locale(
        0x0406, _NAMES_0406, 'Metric', ';', ',', '.', 'kr', 2, 12, ',', '.', 2, ':', '', '', '-',
        ('HH:mm:ss', 'H:mm:ss', 'HH:mm'),
        ('dd-MM-yy', 'yyyy-MM-dd', 'yyyy MM dd'),
        ('d. MMMM yyyy', 'dd. MMMM yyyy'),
    ),
    'Dutch (Belgian)': Locale(
        0x0813, _NAMES_0813, 'Metric', ';', ',', '.', 'BF', 3, 8, ',', '.', 2, ':', '', '', '/',
        ('H:mm:ss', 'HH:mm:ss', "H.mm' u.'", 'H:mm'),
        ('d/MM/yy', 'dd-MM-yy', 'dd.MM.yy'),
        ('dddd d MMMM yyyy', 'dd-MMM-yy', 'd MMMM yyyy', 'dd MMM yy'),
    ),
    'Dutch (Standard)': Locale(
        0x0413, _NAMES_0813, 'Metric', ';', ',', '.', 'fl', 2, 11, ',', '.', 2, ':', '', '', '-',
        ('H:mm:ss', 'HH:mm:ss', 'H:mm', 'H.mm', "HH.mm.ss' uur'", "HH:mm:ss' uur'"),
        ('d-M-yy', 'dd-MM-yy', 'dd/MM/yy', 'dd.MM.yy'),
        ('dddd d MMMM yyyy', 'd-MMM-yy', 'd MMMM yyyy', 'd MMM yy'),
    ),
    'English (Australian)': Locale(
        0x0C09, _NAMES_0C09, 'Metric', ',', '.', ',', '$', 0, 1, '.', ',', 2, ':', '', '', '/',
        ('H:mm:ss', 'HH:mm:ss'),
        ('d/MM/yy', 'd/M/yy', 'dd/MM/yy'),
        ('dddd, d MMMM yyyy', 'd MMMM yyyy'),
    ),
    'English (British)': Locale(
        0x0809, _NAMES_0C09, 'Metric', ',', '.', ',', '£', 0, 1, '.', ',', 2, ':', '', '', '/',
        ('HH:mm:ss', 'H:mm:ss'),
        ('dd/MM/yy', 'd/M/yy', 'd.M.yy'),
        ('dd MMMM yyyy', 'd MMMM yyyy'),
    ),
    'English (Canadian)': Locale(
        0x1009, _NAMES_0C09, 'Metric', ',', '.', ',', '$', 0, 1, '.', ',', 2, ':', 'AM', 'PM', '/',
        ('h:mm:ss tt', 'hh:mm:ss tt', 'HH:mm:ss', 'H:mm:ss'),
        ('dd/MM/yy', 'd/M/yy', 'yy-MM-dd', 'M/dd/yy'),
        ('MMMM d, yyyy', 'd-MMM-yy'),
    ),
    'English (Caribbean)': Locale(
        0x2409, _NAMES_0C09, 'U.S.', ',', '.', ',', '$', 0, 1, '.', ',', 2, ':', 'AM', 'PM', '/',
        ('h:mm:ss tt', 'hh:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('MM/dd/yy',),
        ('dddd, MMMM dd, yyyy', 'MMMM dd, yyyy', 'dddd, dd MMMM, yyyy', 'dd MMMM, yyyy'),
    ),
    'English (Ireland)': Locale(
        0x1809, _NAMES_0C09, 'Metric', ',', '.', ',', 'IR£', 0, 1, '.', ',', 2, ':', '', '', '/',
        ('HH:mm:ss', 'H:mm:ss'),
        ('dd/MM/yy', 'd/M/yy', 'd.M.yy'),
        ('dd MMMM yyyy', 'd MMMM yyyy'),
    ),
    'English (Jamaica)': Locale(
        0x2009, _NAMES_0C09, 'U.S.', ',', '.', ',', 'J$', 0, 1, '.', ',', 2, ':', 'AM', 'PM', '/',
        ('hh:mm:ss tt', 'h:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('dd/MM/yyyy',),
        ('dddd, MMMM dd, yyyy', 'MMMM dd, yyyy', 'dddd, dd MMMM, yyyy', 'dd MMMM, yyyy'),
    ),
    'English (New Zealand)': Locale(
        0x1409, _NAMES_0C09, 'Metric', ',', '.', ',', '$', 0, 1, '.', ',', 2, ':', '', '', '/',
        ('HH:mm:ss', 'H:mm:ss'),
        ('d/MM/yy', 'dd/MM/yy', 'd.MM.yy'),
        ('dddd, d MMMM yyyy', 'd MMMM yyyy'),
    ),
    'English (South Africa)': Locale(
        0x1C09, _NAMES_0C09, 'Metric', ',', '.', ',', 'R', 2, 2, '.', ',', 2, ':', 'AM', 'PM', '/',
        ('hh:mm:ss',),
        ('yy/MM/dd',),
        ('dd MMMM yyyy',),
    ),
    'English (United States)': Locale(
        0x0409, _NAMES_0C09, 'U.S.', ',', '.', ',', '$', 0, 0, '.', ',', 2, ':', 'AM', 'PM', '/',
        ('h:mm:ss tt', 'hh:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('M/d/yy', 'M/d/yyyy', 'MM/dd/yy', 'MM/dd/yyyy', 'yy/MM/dd', 'dd-MMM-yy'),
        ('dddd, MMMM dd, yyyy', 'MMMM dd, yyyy', 'dddd, dd MMMM, yyyy', 'dd MMMM, yyyy'),
    ),
    'Finnish': Locale(
        0x040B, _NAMES_040B, 'Metric', ';', ',', '\xa0', 'mk', 3, 8, ',', '\xa0', 2, ':', '', '', '.',
        ('H:mm:ss', 'HH:mm:ss', 'H:mm'),
        ('d.M.yyyy', 'dd.MM.yyyy', 'd.M.yy', 'yyyy-MM-dd'),
        ("d. MMMM'ta 'yyyy", "dd. MMMM'ta 'yyyy"),
    ),
    'French (Belgian)': Locale(
        0x080C, _NAMES_080C, 'Metric', ';', ',', '.', 'FB', 3, 8, ',', '.', 2, ':', '', '', '/',
        ('H:mm:ss', 'HH:mm:ss', 'H.mm', "H' h 'mm", "H' h 'm' min 's' s '"),
        ('d/MM/yy', 'dd.MM.yy', 'yy/MM/dd', 'dd-MM-yy'),
        ('dddd d MMMM yyyy', 'd MMMM yyyy', 'dd-MMM-yy'),
    ),
    'French (Canadian)': Locale(
        0x0C0C, _NAMES_080C, 'Metric', ';', ',', '\xa0', '$', 3, 4, ',', '\xa0', 2, ':', '', '', '-',
        ('HH:mm:ss', 'H:mm:ss', "H' h 'mm", 'H:mm'),
        ('yy-MM-dd', 'dd-MM-yy', 'yy MM dd', 'dd/MM/yy'),
        ('d MMMM, yyyy', 'd MMM yyyy'),
    ),
    'French (Luxembourg)': Locale(
        0x140C, _NAMES_080C, 'Metric', ';', ',', '\xa0', 'F', 3, 8, ',', '\xa0', 2, ':', '', '', '/',
        ('HH:mm:ss', 'H:mm:ss', 'HH.mm', "HH' h 'mm"),
        ('dd/MM/yy', 'dd.MM.yy', 'dd-MM-yy', 'dd/MM/yyyy'),
        ('dddd d MMMM yyyy', 'd MMM yy', 'd MMMM yyyy'),
    ),
    'French (Standard)': Locale(
        0x040C, _NAMES_080C, 'Metric', ';', ',', '\xa0', 'F', 3, 8, ',', '\xa0', 2, ':', '', '', '/',
        ('HH:mm:ss', 'H:mm:ss', 'HH.mm', "HH' h 'mm"),
        ('dd/MM/yy', 'dd.MM.yy', 'dd-MM-yy', 'dd/MM/yyyy'),
        ('dddd d MMMM yyyy', 'd MMM yy', 'd MMMM yyyy'),
    ),
    'French (Swiss)': Locale(
        0x100C, _NAMES_080C, 'Metric', ';', '.', "'", 'SFr.', 2, 2, '.', "'", 2, ':', '', '', '.',
        ('HH:mm:ss', 'H:mm:ss', "HH.mm' h'"),
        ('dd.MM.yy', 'dd. M. yy', 'd.M.yy'),
        ('dddd, d. MMMM yyyy', 'd. MMMM yyyy', 'd MMM yy'),
    ),
    'German (Austrian)': Locale(
        0x0C07, _NAMES_0C07, 'Metric', ';', ',', '.', 'öS', 2, 9, ',', '.', 2, ':', '', '', '.',
        ('HH:mm:ss', 'H:mm:ss', 'HH:mm', "HH:mm' Uhr'"),
        ('dd.MM.yy', 'dd.M.yyyy'),
        ('dddd, dd. MMMM yyyy', 'd.MMMM yyyy', 'd.MMMyyyy', 'd MMM yyyy'),
    ),
    'German (Liechtenstein)': Locale(
        0x1407, _NAMES_1407, 'Metric', ';', '.', "'", 'CHF', 2, 2, '.', "'", 2, ':', '', '', '.',
        ('HH:mm:ss', 'H:mm:ss', "H.mm' h'", "HH.mm' h'", "H.mm' Uhr'"),
        ('dd.MM.yy', 'd.MM.yy', 'dd. M. yy', 'd.M.yy'),
        ('dddd, d. MMMM yyyy', 'd. MMMM yyyy', 'd. MMM yy'),
    ),
    'German (Luxembourg)': Locale(
        0x1007, _NAMES_1407, 'Metric', ';', ',', '.', 'F', 3, 8, ',', '.', 2, ':', '', '', '.',
        ('HH:mm:ss', 'H:mm:ss', 'H.mm', "H.mm' Uhr '"),
        ('dd.MM.yy', 'd.MM.yy', 'd.M.yy', 'd.M.yyyy'),
        ('dddd, d. MMMM yyyy', 'd. MMMM yyyy', 'd. MMM yyyy'),
    ),
    'German (Standard)': Locale(
        0x0407, _NAMES_1407, 'Metric', ';', ',', '.', 'DM', 3, 8, ',', '.', 2, ':', '', '', '.',
        ('HH:mm:ss', 'H:mm:ss', 'H.mm', "H.mm' Uhr '"),
        ('dd.MM.yy', 'd.MM.yy', 'd.M.yy', 'd.M.yyyy'),
        ('dddd, d. MMMM yyyy', 'd. MMMM yyyy', 'd. MMM yyyy'),
    ),
    'German (Swiss)': Locale(
        0x0807, _NAMES_1407, 'Metric', ';', '.', "'", 'SFr.', 2, 2, '.', "'", 2, ':', '', '', '.',
        ('HH:mm:ss', 'H:mm:ss', "H.mm' h'", "HH.mm' h'", "H.mm' Uhr'"),
        ('dd.MM.yy', 'd.MM.yy', 'dd. M. yy', 'd.M.yy'),
        ('dddd, d. MMMM yyyy', 'd. MMMM yyyy', 'd. MMM yy'),
    ),
    'Icelandic': Locale(
        0x040F, _NAMES_040F, 'Metric', ';', ',', '.', 'kr.', 3, 8, ',', '.', 2, ':', '', '', '.',
        ('HH:mm:ss', 'H:mm:ss', 'HH:mm'),
        ('d.M.yyyy', 'dd.MM.yy', 'd. M. yyyy.', "d. M. 'yy.", 'yy MM dd'),
        ('d. MMMM yyyy', 'dd. MMMM yyyy'),
    ),
    'Indonesian': Locale(
        0x0421, _NAMES_0421, 'Metric', ';', ',', '.', 'Rp', 0, 0, ',', '.', 0, ':', '', '', '/',
        ('H:mm:ss',),
        ('dd/MM/yy',),
        ('dd MMMM yyyy',),
    ),
    'Italian (Standard)': Locale(
        0x0410, _NAMES_0410, 'Metric', ';', ',', '.', 'L.', 2, 9, '', '.', 0, '.', '', '', '/',
        ('H.mm.ss', 'HH.mm.ss', 'H.mm', 'H:mm'),
        ('dd/MM/yy', 'dd/MM/yyyy', 'dd.M.yy', 'd/M/yy'),
        ('dddd d MMMM yyyy', 'd-MMM-yy', 'd MMMM yyyy'),
    ),
    'Italian (Swiss)': Locale(
        0x0810, _NAMES_0810, 'Metric', ';', '.', "'", 'SFr.', 2, 2, '.', "'", 2, ':', '', '', '.',
        ('HH:mm:ss', 'H:mm:ss', "H.mm' h'"),
        ('dd.MM.yy', 'dd. MM. yy', 'd/M/yy', 'dd.M.yy'),
        ('dddd, d. MMMM yyyy', 'd-MMM-yy', 'd MMMM yyyy'),
    ),
    'Norwegian (Bokmal)': Locale(
        0x0414, _NAMES_0414, 'Metric', ';', ',', '\xa0', 'kr', 2, 2, ',', '\xa0', 2, ':', '', '', '.',
        ('HH:mm:ss', 'H:mm:ss', "'kl 'HH.mm", 'HH.mm.ss'),
        ('dd.MM.yy', 'yyyy-MM-dd', 'd.M.yy'),
        ('d. MMMM yyyy', 'dd. MMMM yyyy'),
    ),
    'Norwegian (Nynorsk)': Locale(
        0x0814, _NAMES_0814, 'Metric', ';', ',', '\xa0', 'kr', 2, 2, ',', '\xa0', 2, ':', '', '', '.',
        ('HH:mm:ss', 'H:mm:ss', "'kl 'HH.mm", 'HH.mm.ss'),
        ('dd.MM.yy', 'yyyy-MM-dd', 'd.M.yy'),
        ('d. MMMM yyyy', 'dd. MMMM yyyy'),
    ),
    'Portuguese (Brazilian)': Locale(
        0x0416, _NAMES_0416, 'Metric', ';', ',', '.', 'R$', 0, 0, ',', '.', 2, ':', '', '', '/',
        ('HH:mm:ss', 'H:mm:ss'),
        ('dd/MM/yy', 'dd/MM/yyyy', 'yyyy.MM.dd'),
        ("dddd, d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Portuguese (Standard)': Locale(
        0x0816, _NAMES_0416, 'Metric', ';', ',', '.', 'Esc.', 3, 8, '$', '.', 2, ':', '', '', '-',
        ('H:mm:ss', 'HH:mm:ss', "HH'H'mm'm'"),
        ('dd-MM-yyyy', 'yy.MM.dd', 'd.M.yy', 'dd/MM/yy', 'yyyy-MM-dd'),
        ("dddd, d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy", 'd/MMM/yy', 'd.MMM.yy'),
    ),
    'Spanish (Argentina)': Locale(
        0x2C0A, _NAMES_2C0A, 'Metric', ',', ',', '.', '$', 0, 0, ',', '.', 2, ':', 'AM', 'PM', '/',
        ('HH:mm:ss', 'H:mm:ss', 'hh:mm:ss tt', 'h:mm:ss tt'),
        ('dd/MM/yyyy', 'd/M/yy', 'dd/MM/yy', 'dd-MM-yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Chile)': Locale(
        0x340A, _NAMES_2C0A, 'Metric', ',', ',', '.', 'Ch$', 0, 12, ',', '.', 2, ':', 'AM', 'PM', '-',
        ('hh:mm:ss tt', 'h:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('dd-MM-yyyy', 'dd-MM-yy', 'dd/MM/yy', 'd/M/yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Colombia)': Locale(
        0x240A, _NAMES_2C0A, 'Metric', ',', '.', ',', 'C$', 0, 0, '.', ',', 2, ':', 'AM', 'PM', '/',
        ('hh:mm:ss tt', 'h:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('d/MM/yyyy', 'd/M/yy', 'dd/MM/yy', 'dd-MM-yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Costa Rica)': Locale(
        0x140A, _NAMES_2C0A, 'Metric', ',', '.', ',', 'C', 0, 0, '.', ',', 2, ':', 'AM', 'PM', '/',
        ('hh:mm:ss tt', 'h:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('dd/MM/yyyy', 'd/M/yy', 'dd/MM/yy', 'dd-MM-yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Dominican Republic)': Locale(
        0x1C0A, _NAMES_2C0A, 'Metric', ',', '.', ',', 'RD$', 0, 0, '.', ',', 2, ':', 'AM', 'PM', '/',
        ('hh:mm:ss tt', 'h:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('MM/dd/yyyy', 'd/M/yy', 'dd/MM/yy', 'dd-MM-yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Ecuador)': Locale(
        0x300A, _NAMES_2C0A, 'Metric', ',', '.', ',', 'S/', 0, 2, '.', ',', 2, ':', 'AM', 'PM', '/',
        ('hh:mm:ss tt', 'h:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('dd/MM/yyyy', 'd/M/yy', 'dd/MM/yy', 'dd-MM-yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Guatemala)': Locale(
        0x100A, _NAMES_2C0A, 'Metric', ',', '.', ',', 'Q', 0, 0, '.', ',', 2, ':', 'AM', 'PM', '/',
        ('hh:mm:ss tt', 'h:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('d/MM/yyyy', 'd/M/yy', 'dd/MM/yy', 'dd-MM-yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Mexican)': Locale(
        0x080A, _NAMES_2C0A, 'Metric', ',', '.', ',', '$', 0, 0, '.', ',', 2, ':', 'AM', 'PM', '/',
        ('h:mm:ss tt', 'hh:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('d/MM/yy', 'd/M/yy', 'dd/MM/yy', 'dd-MM-yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Modern Sort)': Locale(
        0x0C0A, _NAMES_0C0A, 'Metric', ';', ',', '.', 'Pts', 3, 8, ',', '.', 0, ':', '', '', '/',
        ('H:mm:ss', 'HH:mm:ss', 'HH:mm', "HH'H'mm'''"),
        ('d/MM/yy', 'dd/MM/yy', 'dd-MM-yy', 'dd.MM.yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Panama)': Locale(
        0x180A, _NAMES_2C0A, 'Metric', ',', '.', ',', 'B', 0, 0, '.', ',', 2, ':', 'AM', 'PM', '/',
        ('hh:mm:ss tt', 'h:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('MM/dd/yyyy', 'd/M/yy', 'dd/MM/yy', 'dd-MM-yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Paraguay)': Locale(
        0x3C0A, _NAMES_2C0A, 'Metric', ',', ',', '.', 'G', 0, 0, ',', '.', 2, ':', 'AM', 'PM', '/',
        ('hh:mm:ss tt', 'h:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('dd/MM/yyyy', 'd/M/yy', 'dd/MM/yy', 'dd-MM-yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Peru)': Locale(
        0x280A, _NAMES_2C0A, 'Metric', ';', ',', '.', 'S/', 0, 2, ',', '.', 2, ':', 'AM', 'PM', '/',
        ('hh:mm:ss tt', 'h:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('dd/MM/yyyy', 'd/M/yy', 'dd/MM/yy', 'dd-MM-yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Traditional Sort)': Locale(
        0x040A, _NAMES_0C0A, 'Metric', ';', ',', '.', 'Pts', 3, 8, ',', '.', 0, ':', '', '', '/',
        ('H:mm:ss', 'HH:mm:ss', 'HH:mm', "HH'H'mm'''"),
        ('d/MM/yy', 'd/M/yy', 'dd-MM-yy', 'dd.MM.yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Uruguay)': Locale(
        0x380A, _NAMES_2C0A, 'Metric', ',', ',', '.', 'NU$', 2, 0, ',', '.', 2, ':', 'AM', 'PM', '/',
        ('hh:mm:ss tt', 'h:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('dd/MM/yyyy', 'd/M/yy', 'dd/MM/yy', 'dd-MM-yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Spanish (Venezuela)': Locale(
        0x200A, _NAMES_2C0A, 'Metric', ',', ',', '.', 'Bs', 0, 12, ',', '.', 2, ':', 'AM', 'PM', '/',
        ('hh:mm:ss tt', 'h:mm:ss tt', 'H:mm:ss', 'HH:mm:ss'),
        ('dd/MM/yyyy', 'd/M/yy', 'dd/MM/yy', 'dd-MM-yy'),
        ("dddd d' de 'MMMM' de 'yyyy", "d' de 'MMMM' de 'yyyy"),
    ),
    'Swedish': Locale(
        0x041D, _NAMES_041D, 'Metric', ';', ',', '\xa0', 'kr', 3, 8, ',', '.', 2, ':', '', '', '-',
        ('HH:mm:ss', 'H:mm:ss', "'kl 'H:mm"),
        ('yyyy-MM-dd', 'yy-MM-dd'),
        ("' den 'd MMMM yyyy", "' den 'dd MMMM yyyy"),
    ),
}
