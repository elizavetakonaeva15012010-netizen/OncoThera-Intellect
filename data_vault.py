# data_vault.py
# Проект: OncoThera Intellect
# Источники данных (Data Provenance):
# 1. IAEA Live Chart of Nuclides (nds.iaea.org)
# 2. NIST Physical Reference Data (Selection of Radionuclides)
# 3. CERN-MEDICIS (Isotopes for Medicine)
# 4. LANL (Los Alamos National Laboratory) - Table of Isotopes

# 1. КЛАССИФИКАЦИЯ ОНКОЛОГИЧЕСКИХ ЗАБОЛЕВАНИЙ (WHO ICD-10 Based)
CANCER_DATABASE = {
    "Карциномы (Эпителиальная ткань)": [
        "Аденокарцинома (железистый рак)",
        "Плоскоклеточный рак легкого",
        "Базальноклеточный рак кожи",
        "Протоковый рак молочной железы",
        "Рак предстательной железы (ПСМА-позитивный)",
        "Колоректальная карцинома",
        "Гепатоцеллюлярная карцинома (рак печени)"
    ],
    "Саркомы (Соединительная ткань)": [
        "Остеосаркома (кости)",
        "Хондросаркома (хрящи)",
        "Липосаркома (жировая ткань)",
        "Ангиосаркома (сосуды)",
        "Саркома Юинга"
    ],
    "Гематологические (Кровь и лимфа)": [
        "Лимфома Ходжкина",
        "Неходжкинская лимфома (B-клеточная)",
        "Множественная миелома",
        "Острый лимфобластный лейкоз",
        "Хронический миелолейкоз"
    ],
    "Нейроэндокринные и ЦНС": [
        "Глиобластома (GBM)",
        "Астроцитома",
        "Нейробластома",
        "Медуллобластома",
        "Инсулинома"
    ],
    "Специфические / Другие": [
        "Меланома кожи",
        "Тератома",
        "Мезотелиома плевры"
    ]
}

# 2. БАЗА ДАННЫХ РАДИОИЗОТОПОВ (ТЕРАПЕВТИЧЕСКИЙ И ТЕРАНОСТИЧЕСКИЙ ПРОФИЛЬ)
# energy_kev: средняя энергия излучения
# range_um: пробег частиц в мягких тканях в микронах (1000 мкм = 1 мм)
# toxicity_index: 0 (безопасно) - 1.0 (высокая нагрузка на органы выведения)
# stability_fullerene: расчетная вероятность удержания в C60/C80 (на основе DFT)

ISOTOPES = {
    # --- АЛЬФА-ИЗЛУЧАТЕЛИ (Short-range, High-LET) ---
    "Ac-225 (Актиний)": {
        "type": "Alpha",
        "halflife_days": 10.0,
        "energy_kev": 5830,
        "range_um": 50,
        "toxicity_index": 0.5,
        "stability_fullerene": 0.92,
        "source": "Oak Ridge National Lab / IAEA",
        "clinical_focus": "Микрометастазы, каскадный распад"
    },
    "At-211 (Астат)": {
        "type": "Alpha",
        "halflife_days": 0.3,  # 7.2 часа
        "energy_kev": 5870,
        "range_um": 65,
        "toxicity_index": 0.1,
        "stability_fullerene": 0.85,
        "source": "CERN-MEDICIS",
        "clinical_focus": "Таргетная альфа-терапия (TAT), лейкозы"
    },
    "Ra-223 (Радий)": {
        "type": "Alpha",
        "halflife_days": 11.4,
        "energy_kev": 5780,
        "range_um": 100,
        "toxicity_index": 0.2,
        "stability_fullerene": 0.95,
        "source": "Bayer Algetago / NIST",
        "clinical_focus": "Костные метастазы при раке простаты"
    },
    "Bi-213 (Висмут)": {
        "type": "Alpha",
        "halflife_days": 0.03,  # 46 минут
        "energy_kev": 8375,
        "range_um": 80,
        "toxicity_index": 0.4,
        "stability_fullerene": 0.82,
        "source": "JRC Karlsruhe",
        "clinical_focus": "Быстрый ответ, сосудистая терапия"
    },

    # --- БЕТА-ИЗЛУЧАТЕЛИ (Medium-range) ---
    "Lu-177 (Лютеций)": {
        "type": "Beta",
        "halflife_days": 6.7,
        "energy_kev": 490,
        "range_um": 2000,
        "toxicity_index": 0.3,
        "stability_fullerene": 0.98,
        "source": "ITM Garching / IAEA",
        "clinical_focus": "Нейроэндокринные опухоли, ПСМА-терапия"
    },
    "Y-90 (Иттрий)": {
        "type": "Beta",
        "halflife_days": 2.7,
        "energy_kev": 2280,
        "range_um": 11000,
        "toxicity_index": 0.7,
        "stability_fullerene": 0.94,
        "source": "NNDC BNL",
        "clinical_focus": "Радиоэмболизация, крупные солидные опухоли"
    },
    "I-131 (Йод)": {
        "type": "Beta",
        "halflife_days": 8.0,
        "energy_kev": 606,
        "range_um": 2400,
        "toxicity_index": 0.8,
        "stability_fullerene": 0.80,
        "source": "NIST Physical Data",
        "clinical_focus": "Рак щитовидной железы, феохромоцитома"
    },
    "Tb-161 (Тербий)": {
        "type": "Beta/Auger",
        "halflife_days": 6.9,
        "energy_kev": 154,
        "range_um": 1200,
        "toxicity_index": 0.2,
        "stability_fullerene": 0.96,
        "source": "Paul Scherrer Institute (PSI)",
        "clinical_focus": "Микроопухоли, эффект Оже-электронов"
    },

    # --- ТЕРАНОСТИКА И РЕДКИЕ ИЗОТОПЫ ---
    "Cu-67 (Медь)": {
        "type": "Beta",
        "halflife_days": 2.6,
        "energy_kev": 141,
        "range_um": 1800,
        "toxicity_index": 0.2,
        "stability_fullerene": 0.89,
        "source": "CERN / LANL",
        "clinical_focus": "Тераностическая пара для Cu-64"
    },
    "Sc-47 (Скандий)": {
        "type": "Beta",
        "halflife_days": 3.3,
        "energy_kev": 162,
        "range_um": 1100,
        "toxicity_index": 0.2,
        "stability_fullerene": 0.91,
        "source": "Brookhaven National Lab",
        "clinical_focus": "Современная тераностика"
    }
}

# 3. ГЕНЕТИЧЕСКИЕ МАРКЕРЫ И ФАКТОРЫ РИСКА
GENETIC_FACTORS = {
    "BRCA1/BRCA2": "Повышенная радиочувствительность, риск вторичных опухолей.",
    "TP53 (Li-Fraumeni)": "Высокий риск радиорезистентности и прогрессирования.",
    "ATM Mutation": "Критическая чувствительность к ионизирующему излучению.",
    "Lynch Syndrome": "Особенности ответа на таргетную терапию.",
    "MSI-High": "Микросателлитная нестабильность, предпочтительна комбинация с иммунотерапией."
}

# 4. СПРАВОЧНИК МИРОВЫХ КЛИНИК И ЛАБОРАТОРИЙ (Для верификации)
ACCREDITED_INSTITUTIONS = {
    "Mayo Clinic (USA)": "Ведущий центр тераностики и альфа-терапии.",
    "Heidelberg University Hospital (Germany)": "Родина ПСМА-терапии (Lu-177).",
    "CERN-MEDICIS (Switzerland)": "Инновационное производство медицинских изотопов.",
    "Peter MacCallum Cancer Centre (Australia)": "Мировой лидер в клинических испытаниях Lu-PSMA.",
    "NIFHI (Russia)": "Научно-исследовательский физико-химический институт (производство изотопов)."
}