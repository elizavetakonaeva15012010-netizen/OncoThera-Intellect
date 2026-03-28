import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go  # Новый импорт для 3D
import numpy as np  # Новый импорт для 3D-модели
import logic
from data_vault import CANCER_DATABASE, ACCREDITED_INSTITUTIONS

# 1. Настройка страницы
st.set_page_config(page_title="OncoThera Intellect", layout="wide", page_icon="🧬")

# 2. Визуальный стиль (CSS)
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .stMetric { 
        background-color: #1f2937; 
        padding: 15px; 
        border-radius: 10px; 
        border: 1px solid #3b82f6; 
    }
    div[data-testid="stExpander"] {
        border: 1px solid #374151;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🧬 OncoThera Intellect")
st.subheader("Система прецизионного подбора радиоизотопных нанокапсул")

# 3. Боковая панель: Анкета пациента
with st.sidebar:
    st.header("📋 Анкета пациента")

    with st.expander("Личные данные", expanded=True):
        age = st.number_input("Возраст", 1, 110, 45)
        gender = st.selectbox("Пол пациента", ["Мужской", "Женский"])
        weight = st.number_input("Вес (кг)", 30, 200, 70)
        height = st.number_input("Рост (см)", 50, 250, 175)
        creatinine = st.number_input("Креатинин крови (мкмоль/л)", 10, 500, 80)

    with st.expander("Клиническая картина", expanded=True):
        tumor_nature = st.radio("Характер опухоли", ["Злокачественная", "Доброкачественная"])
        category = st.selectbox("Группа рака", list(CANCER_DATABASE.keys()))
        specific_type = st.selectbox("Тип", CANCER_DATABASE[category])
        stage = st.select_slider("Стадия (TNM)", options=["I", "II", "III", "IV"], value="II")
        tumor_size = st.number_input("Диаметр опухоли (мм)", 0.1, 150.0, 15.0)
        metastases_count = st.number_input("Количество метастазов", 0, 100, 0)
        prev_radiation = st.checkbox("Была лучевая терапия ранее")
        family = st.radio("Наследственность (рак в роду)", ["Нет", "1-я линия", "2-я линия"])

    with st.expander("Отягчающие факторы", expanded=True):
        kidney = st.checkbox("Почечная недостаточность", key="k_fail")
        liver = st.checkbox("Печёночная недостаточность", key="l_fail")
        heart = st.checkbox("Сердечно-сосудистые заболевания", key="h_fail")
        diabetes = st.checkbox("Сахарный диабет", key="d_fail")
        diabetes_type = "Нет"
        if diabetes:
            diabetes_type = st.radio("Тип диабета", ["1 тип", "2 тип"], key="d_type")

# 4. Подготовка данных для передачи в logic.py
patient_data = {
    "age": age, "gender": gender, "weight": weight, "height": height,
    "creatinine": creatinine, "prev_radiation": prev_radiation,
    "kidney_fail": kidney, "liver_fail": liver, "heart_disease": heart,
    "diabetes": diabetes, "diabetes_type": diabetes_type,
    "tumor_nature": tumor_nature, "specific_type": specific_type,
    "stage": stage, "tumor_size_mm": tumor_size, "metastases_count": metastases_count,
    "family_history": family
}

# 5. Основная область интерфейса
col_main, col_info = st.columns([2, 1])

with col_main:
    if st.button("🚀 ЗАПУСТИТЬ АНАЛИЗ СИСТЕМЫ"):
        # Получение результатов из логического модуля
        results = logic.calculate_isotope_rating(patient_data)
        best = results[0]

        # --- ВЫВОД ЛУЧШЕГО ВАРИАНТА ---
        st.subheader("🏆 Оптимальная конфигурация")
        st.markdown(f"""
        <div style="background-color: #1f2937; padding: 25px; border-radius: 15px; border-left: 10px solid #3b82f6; margin-bottom: 20px;">
            <h2 style="color: #3b82f6; margin:0;">Рекомендован: {best['name']}</h2>
            <p style="font-size: 18px; margin-top:10px;">Тип: <b>{best['type']}</b> | BSA пациента: <b>{best['bsa_value']} м²</b></p>
        </div>
        """, unsafe_allow_html=True)

        # Метрики эффективности лидера
        m1, m2, m3 = st.columns(3)
        m1.metric("Эффективность (TCP)", f"{int(best['tcp'] * 100)}%")
        m2.metric("Курс (дней)", best['duration'])
        m3.metric("Восстановление", f"{best['recovery']} нед.")

        with st.expander("📝 Подробное обоснование выбора лидера", expanded=True):
            for r in best['reasons']:
                st.write(f"✅ {r}")

        # --- БЛОК КЛИНИЧЕСКОЙ ВИЗУАЛИЗАЦИИ (2D графики) ---
        st.write("---")
        st.subheader("📊 Клиническая визуализация данных")

        df_viz = pd.DataFrame(results[:7])

        # График TCP vs NTCP
        fig_scatter = px.scatter(
            df_viz, x="ntcp", y="tcp", text="name",
            labels={"ntcp": "NTCP (риск осложнений)", "tcp": "TCP (контроль опухоли)"},
            title="TCP vs NTCP: Баланс контроля опухоли и рисков"
        )
        fig_scatter.update_traces(marker=dict(size=15, color='#3b82f6'), textposition='top center')
        st.plotly_chart(fig_scatter, use_container_width=True)

        # Графики Активности и Дозы
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(px.bar(df_viz, x="name", y="activity", title="Активность изотопов (МБк)",
                                   color_discrete_sequence=['#f39c12']), use_container_width=True)
        with c2:
            st.plotly_chart(px.bar(df_viz, x="name", y="dose", title="Расчётная доза (Гр)",
                                   color_discrete_sequence=['#27ae60']), use_container_width=True)

        # --- БЛОК 3D-ВИЗУАЛИЗАЦИИ ОПУХОЛИ ---
        st.write("---")
        st.subheader("🌐 3D-моделирование дозового поля")

        # Имитация 3D-опухоли (сфера)
        phi, theta = np.mgrid[0:2 * np.pi:20j, 0:np.pi:10j]

        # Размер опухоли зависит от введенного значения
        tumor_radius = patient_data['tumor_size_mm'] / 20  # Конвертируем мм в условные единицы для 3D

        x = tumor_radius * np.cos(phi) * np.sin(theta)
        y = tumor_radius * np.sin(phi) * np.sin(theta)
        z = tumor_radius * np.cos(theta)

        # Цвет опухоли меняется в зависимости от эффективности (TCP)
        # Чем выше TCP, тем "чище" выглядит опухоль (меньше красного, больше зеленого)
        color_val = max(0, min(int(255 * (1 - best['tcp'])), 255))
        tumor_color = f'rgb({color_val}, {255 - color_val}, 0)'  # От красного к зеленому

        fig_3d = go.Figure(data=[go.Mesh3d(x=x.flatten(), y=y.flatten(), z=z.flatten(),
                                           opacity=0.6,
                                           color=tumor_color,  # Динамический цвет
                                           # Добавим имитацию рассеивания дозы вокруг
                                           intensity=np.linspace(0, 1, len(x.flatten())),
                                           colorscale=[[0, 'blue'], [1, 'red']])])

        fig_3d.update_layout(
            title=f"Модель опухоли (размер: {patient_data['tumor_size_mm']} мм)",
            scene_aspectmode='cube',  # Для сохранения пропорций
            scene=dict(
                xaxis_title='X',
                yaxis_title='Y',
                zaxis_title='Z',
                bgcolor='#1e1e1e'
            ),
            height=500
        )
        st.plotly_chart(fig_3d, use_container_width=True)

        st.info(
            f"💡 **Пояснение к 3D-модели:** Представлена {patient_data['tumor_nature']} опухоль диаметром {patient_data['tumor_size_mm']} мм. Цвет модели меняется от красного (низкий TCP) до зеленого (высокий TCP), визуализируя прогнозируемый контроль опухоли.")

        # --- АЛЬТЕРНАТИВНЫЕ ВАРИАНТЫ ---
        st.write("---")
        st.subheader("🔄 Альтернативные изотопы по приоритету")
        for iso in results[1:7]:
            with st.expander(f"⭐ {iso['name']} (Балл: {iso['final_score']})"):
                col_met1, col_met2, col_met3 = st.columns(3)
                col_met1.metric("Эффективность", f"{iso['efficiency']}%")
                col_met2.metric("Курс (дней)", iso['duration'])
                col_met3.metric("Восстановление", f"{iso['recovery']} нед.")

                st.write("**Анализ рисков и преимуществ:**")
                for r in iso['reasons']:
                    st.write(f"🔹 {r}")
                st.caption(f"Источник данных: {iso['source']}")

st.write("---")
st.subheader("🔍 Анализ устойчивости модели")
sensitivity_df = logic.run_sensitivity_analysis(patient_data)
st.table(sensitivity_df)

# 6. Правая колонка: База верификации (видна всегда)
with col_info:
    st.info("### База верификации")
    st.write("Данные для расчетов предоставлены:")
    for inst in ACCREDITED_INSTITUTIONS.keys():
        st.write(f"🔸 **{inst}**")

    st.markdown("---")
    st.warning("⚠️ **Внимание:** Программа является исследовательской моделью и не заменяет консультацию врача.")