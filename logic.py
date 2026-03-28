import math
import pandas as pd
from data_vault import ISOTOPES


def calculate_isotope_rating(patient_data):
    # 1. Расчет площади поверхности тела (BSA) по Мостеллеру
    bsa = math.sqrt((patient_data['height'] * patient_data['weight']) / 3600)
    scored_isotopes = []

    for name, info in ISOTOPES.items():
        score = 65.0
        reasons = []

        # --- 2. ГЕНЕТИЧЕСКИЙ ФАКТОР ---
        if patient_data['family_history'] == "1-я линия":
            score += 15
            reasons.append("🧬 Высокая генетическая нагрузка: приоритет радикальной терапии")
        elif patient_data['family_history'] == "2-я линия":
            score += 7
            reasons.append("🧬 Наличие семейного анамнеза: учтена предрасположенность")

        # --- 3. КЛИНИЧЕСКИЕ ОСЛОЖНЕНИЯ (Штрафы к Score) ---
        if patient_data['kidney_fail'] or patient_data['creatinine'] > 110:
            score -= 25
            reasons.append("⚠️ Риск нефротоксичности: требуется коррекция активности")

        if patient_data['heart_disease']:
            score -= 10
            reasons.append("⚠️ Сердечно-сосудистая патология: мониторинг гемодинамики")

        # --- 4. РАДИОБИОЛОГИЧЕСКОЕ МОДЕЛИРОВАНИЕ (TCP и NTCP) ---
        if info['type'] == "Alpha":
            tcp_base = 0.85 + (0.1 if patient_data['stage'] == "IV" else 0)
        else:
            tcp_base = 0.75 - (patient_data['metastases_count'] * 0.02)

        tcp = round(max(0.1, min(tcp_base, 0.99)), 2)

        ntcp_base = (info['toxicity_index'] * 0.25)
        if patient_data['kidney_fail']: ntcp_base += 0.20
        if patient_data['diabetes']: ntcp_base += 0.10

        ntcp = round(max(0.01, min(ntcp_base, 0.95)), 2)

        # --- 5. ДОЗИРОВКА И КУРС ---
        efficiency = round(tcp * 100, 1)
        recovery = round(2.0 + (info['toxicity_index'] * 3) + (1.5 if patient_data['age'] > 60 else 0), 1)
        duration = round(info['halflife_days'] * 4.5, 1)

        activity = 50000
        dose_multiplier = 1.2 if info['type'] == "Alpha" else 1.0
        dose = round(20 * (bsa / 1.73) * dose_multiplier * (0.8 if patient_data['kidney_fail'] else 1), 1)

        # --- ИНТЕЛЛЕКТУАЛЬНЫЕ ОБОСНОВАНИЯ ---
        if tcp > 0.85:
            reasons.append(f"🎯 Высокая вероятность контроля опухоли (TCP: {int(tcp * 100)}%)")

        if ntcp < 0.15:
            reasons.append("🛡️ Высокий профиль безопасности для окружающих тканей")

        if info['type'] == "Alpha" and patient_data['metastases_count'] > 2:
            reasons.append("☢️ Альфа-терапия эффективна при множественных метастазах")

        if not reasons:
            reasons.append("✅ Соответствует стандартному протоколу терапии")

        # --- 6. СБОРКА ОБЪЕКТА ---
        scored_isotopes.append({
            "name": name,
            "final_score": round(score, 1),
            "efficiency": efficiency,
            "duration": duration,
            "recovery": recovery,
            "bsa_value": round(bsa, 2),
            "reasons": reasons,
            "type": info['type'],
            "source": info['source'],
            "focus": info['clinical_focus'],
            "tcp": tcp,
            "ntcp": ntcp,
            "activity": activity,
            "dose": dose
        })

    scored_isotopes.sort(key=lambda x: x['final_score'], reverse=True)
    return scored_isotopes


# --- НОВАЯ ФУНКЦИЯ: АНАЛИЗ ЧУВСТВИТЕЛЬНОСТИ ---
def run_sensitivity_analysis(original_patient_data):
    """Проверяет, изменится ли выбор лидера при изменении параметров пациента"""
    sensitivity_results = []

    # Параметры: (Название, величина изменения)
    params_to_test = {
        'age': ("Возраст", 10),
        'creatinine': ("Креатинин", 30),
        'weight': ("Вес", 10),
        'metastases_count': ("Метастазы", 2)
    }

    original_results = calculate_isotope_rating(original_patient_data)
    original_best = original_results[0]['name']

    for param, (label, delta) in params_to_test.items():
        # Тестируем увеличение параметра
        modified_data = original_patient_data.copy()
        modified_data[param] += delta

        new_results = calculate_isotope_rating(modified_data)
        new_best = new_results[0]['name']

        status = "✅ Стабильно" if new_best == original_best else f"🔄 Смена на {new_best}"

        sensitivity_results.append({
            "Фактор": label,
            "Изменение": f"+{delta}",
            "Статус рекомендации": status,
            "Новый TCP": f"{int(new_results[0]['tcp'] * 100)}%",
            "Риск (NTCP)": f"{int(new_results[0]['ntcp'] * 100)}%"
        })

    return pd.DataFrame(sensitivity_results)