import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px

# Настройка страницы
st.set_page_config(
    page_title="Управление запасами ресторана",
    page_icon="🍽️",
    layout="wide"
)

# Заголовок приложения
st.title("🍽️ AI Restaurant Inventory Management")
st.markdown("Система управления закупками и складами ресторана с ИИ")

# Инициализация данных
if 'inventory' not in st.session_state:
    sample_data = {
        'Товар': ['Мука', 'Сахар', 'Масло оливковое', 'Помидоры', 'Сыр', 'Мясо', 'Лук', 'Чеснок'],
        'SKU': ['FL001', 'SW001', 'OL001', 'VG001', 'CH001', 'MT001', 'VG002', 'VG003'],
        'Количество': [150, 80, 30, 45, 25, 35, 60, 20],
        'Единица': ['кг', 'кг', 'л', 'кг', 'кг', 'кг', 'кг', 'кг'],
        'Мин_остаток': [50, 30, 10, 20, 10, 15, 25, 5],
        'Срок_годности': [
            datetime.now() + timedelta(days=30),
            datetime.now() + timedelta(days=60),
            datetime.now() + timedelta(days=45),
            datetime.now() + timedelta(days=5),
            datetime.now() + timedelta(days=15),
            datetime.now() + timedelta(days=10),
            datetime.now() + timedelta(days=20),
            datetime.now() + timedelta(days=25)
        ]
    }
    st.session_state.inventory = pd.DataFrame(sample_data)

if 'recipes' not in st.session_state:
    st.session_state.recipes = {
        'Пицца Маргарита': {'Мука': 0.3, 'Сыр': 0.2, 'Помидоры': 0.4, 'Масло оливковое': 0.05},
        'Паста Карбонара': {'Мука': 0.2, 'Сыр': 0.15, 'Мясо': 0.3, 'Чеснок': 0.02},
        'Салат Греческий': {'Помидоры': 0.3, 'Лук': 0.1, 'Масло оливковое': 0.03}
    }

if 'attendance' not in st.session_state:
    dates = pd.date_range(start='2024-01-01', end='2024-01-30', freq='D')
    attendance = np.random.randint(50, 150, size=len(dates))
    st.session_state.attendance = pd.DataFrame({
        'Дата': dates,
        'Посетители': attendance
    })

# Функции
def add_product(name, sku, quantity, unit, min_quantity, expiry):
    new_row = {
        'Товар': name, 'SKU': sku, 'Количество': quantity, 
        'Единица': unit, 'Мин_остаток': min_quantity, 'Срок_годности': expiry
    }
    st.session_state.inventory = pd.concat([
        st.session_state.inventory, 
        pd.DataFrame([new_row])
    ], ignore_index=True)

def check_alerts():
    alerts = []
    df = st.session_state.inventory
    
    # Проверка низкого запаса
    low_stock = df[df['Количество'] <= df['Мин_остаток']]
    for _, item in low_stock.iterrows():
        alerts.append(f"⚠️ Низкий запас: {item['Товар']} ({item['Количество']} {item['Единица']})")
    
    # Проверка срока годности
    expiry_alerts = df[df['Срок_годности'] <= datetime.now() + timedelta(days=7)]
    for _, item in expiry_alerts.iterrows():
        days = (item['Срок_годности'] - datetime.now()).days
        alerts.append(f"⏰ Истекает срок: {item['Товар']} (осталось {days} дней)")
    
    return alerts

def predict_usage():
    if not st.session_state.recipes:
        return None
    
    avg_attendance = st.session_state.attendance['Посетители'].mean()
    usage_forecast = {}
    
    for dish, ingredients in st.session_state.recipes.items():
        for ing, amount in ingredients.items():
            daily_usage = amount * avg_attendance * 0.1
            if ing in usage_forecast:
                usage_forecast[ing] += daily_usage
            else:
                usage_forecast[ing] = daily_usage
    
    return usage_forecast

# Боковая панель
st.sidebar.title("Навигация")
page = st.sidebar.radio("Выберите раздел:", [
    "📊 Обзор запасов", 
    "📦 Управление складом", 
    "🍳 Рецепты", 
    "📈 Прогнозы",
    "⚠️ Оповещения"
])

# Основной контент
if page == "📊 Обзор запасов":
    st.header("📊 Обзор запасов")
    
    # Метрики
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Всего товаров", len(st.session_state.inventory))
    with col2:
        low_count = len(st.session_state.inventory[
            st.session_state.inventory['Количество'] <= st.session_state.inventory['Мин_остаток']
        ])
        st.metric("Низкий запас", low_count)
    with col3:
        exp_count = len(st.session_state.inventory[
            st.session_state.inventory['Срок_годности'] <= datetime.now() + timedelta(days=7)
        ])
        st.metric("Скоро истекает", exp_count)
    
    # Графики
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.bar(
            st.session_state.inventory,
            x='Товар',
            y='Количество',
            title="Текущие запасы",
            color='Количество'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Простая категоризация для круговой диаграммы
        categories = []
        for item in st.session_state.inventory['Товар']:
            if any(x in item.lower() for x in ['мука', 'сахар']):
                categories.append('Бакалея')
            elif any(x in item.lower() for x in ['масло', 'сыр']):
                categories.append('Жиры/Молочные')
            elif any(x in item.lower() for x in ['мясо']):
                categories.append('Мясо')
            else:
                categories.append('Овощи')
        
        category_df = pd.DataFrame({'Категория': categories})
        category_counts = category_df['Категория'].value_counts()
        
        fig = px.pie(
            values=category_counts.values,
            names=category_counts.index,
            title="Распределение по категориям"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("Таблица инвентаря")
    st.dataframe(st.session_state.inventory, use_container_width=True)

elif page == "📦 Управление складом":
    st.header("📦 Управление складом")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Редактирование инвентаря")
        
        # Простой редактор через форму для каждого товара
        for idx, row in st.session_state.inventory.iterrows():
            with st.expander(f"{row['Товар']} (SKU: {row['SKU']})"):
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    new_qty = st.number_input(
                        "Количество", 
                        value=float(row['Количество']),
                        key=f"qty_{idx}"
                    )
                with col_b:
                    new_min = st.number_input(
                        "Мин. остаток", 
                        value=float(row['Мин_остаток']),
                        key=f"min_{idx}"
                    )
                with col_c:
                    new_expiry = st.date_input(
                        "Срок годности", 
                        value=row['Срок_годности'],
                        key=f"exp_{idx}"
                    )
                
                if st.button("Обновить", key=f"btn_{idx}"):
                    st.session_state.inventory.at[idx, 'Количество'] = new_qty
                    st.session_state.inventory.at[idx, 'Мин_остаток'] = new_min
                    st.session_state.inventory.at[idx, 'Срок_годности'] = new_expiry
                    st.success(f"Обновлено: {row['Товар']}")
                    st.rerun()
    
    with col2:
        st.subheader("Добавить товар")
        
        with st.form("new_product"):
            name = st.text_input("Название товара")
            sku = st.text_input("SKU")
            quantity = st.number_input("Количество", min_value=0.0, value=0.0)
            unit = st.selectbox("Единица", ["кг", "л", "шт", "упак"])
            min_qty = st.number_input("Мин. остаток", min_value=0.0, value=0.0)
            expiry = st.date_input("Срок годности", min_value=datetime.now())
            
            if st.form_submit_button("Добавить"):
                if name and sku:
                    add_product(name, sku, quantity, unit, min_qty, expiry)
                    st.success(f"Добавлен: {name}")
                    st.rerun()
                else:
                    st.error("Заполните название и SKU")

elif page == "🍳 Рецепты":
    st.header("🍳 Технические карты блюд")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Добавить рецепт")
        
        with st.form("new_recipe"):
            dish_name = st.text_input("Название блюда")
            ingredients_text = st.text_area(
                "Ингредиенты (формат: ингредиент: количество)",
                placeholder="Мука: 0.3\nСыр: 0.2\nПомидоры: 0.4"
            )
            
            if st.form_submit_button("Добавить рецепт"):
                if dish_name and ingredients_text:
                    ingredients = {}
                    for line in ingredients_text.split('\n'):
                        if ':' in line:
                            parts = line.split(':', 1)
                            if len(parts) == 2:
                                ing = parts[0].strip()
                                try:
                                    qty = float(parts[1].strip())
                                    ingredients[ing] = qty
                                except ValueError:
                                    st.error(f"Ошибка в количестве: {parts[1]}")
                    
                    st.session_state.recipes[dish_name] = ingredients
                    st.success(f"Добавлен рецепт: {dish_name}")
                else:
                    st.error("Заполните все поля")
    
    with col2:
        st.subheader("Загрузить посещаемость")
        
        uploaded_file = st.file_uploader("CSV файл с данными посещаемости", type="csv")
        if uploaded_file:
            try:
                df = pd.read_csv(uploaded_file)
                st.session_state.attendance = df
                st.success("Данные загружены!")
                st.dataframe(df.head())
            except Exception as e:
                st.error(f"Ошибка загрузки: {e}")
        
        st.subheader("Текущие рецепты")
        for dish, ingredients in st.session_state.recipes.items():
            with st.expander(f"🍽️ {dish}"):
                for ing, qty in ingredients.items():
                    st.write(f"- {ing}: {qty}")

elif page == "📈 Прогнозы":
    st.header("📈 Прогноз расхода сырья")
    
    if st.button("Рассчитать прогноз"):
        forecast = predict_usage()
        
        if forecast:
            # Создаем DataFrame для прогноза
            forecast_df = pd.DataFrame({
                'Ингредиент': list(forecast.keys()),
                'Расход в день': [round(x, 2) for x in forecast.values()]
            }).sort_values('Расход в день', ascending=False)
            
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.bar(
                    forecast_df,
                    x='Ингредиент',
                    y='Расход в день',
                    title="Прогноз дневного расхода",
                    color='Расход в день'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.subheader("Детали прогноза")
                st.dataframe(forecast_df, use_container_width=True)
                
                # Расчет дней до исчерпания
                st.subheader("Оставшийся запас (в днях)")
                days_data = []
                for ing, daily_use in forecast.items():
                    inventory_item = st.session_state.inventory[
                        st.session_state.inventory['Товар'] == ing
                    ]
                    if not inventory_item.empty:
                        current_stock = inventory_item.iloc[0]['Количество']
                        days_left = current_stock / daily_use if daily_use > 0 else 999
                        days_data.append({
                            'Ингредиент': ing,
                            'Дней запаса': round(days_left, 1)
                        })
                
                if days_data:
                    days_df = pd.DataFrame(days_data)
                    st.dataframe(days_df, use_container_width=True)
        else:
            st.warning("Добавьте рецепты для расчета прогноза")

elif page == "⚠️ Оповещения":
    st.header("⚠️ Система оповещений")
    
    alerts = check_alerts()
    
    if alerts:
        st.subheader("Активные оповещения")
        for alert in alerts:
            if "Низкий запас" in alert:
                st.error(alert)
            else:
                st.warning(alert)
        
        # Визуализация
        st.subheader("Статистика оповещений")
        
        alert_types = {
            'Низкий запас': len([a for a in alerts if "Низкий запас" in a]),
            'Истекает срок': len([a for a in alerts if "Истекает срок" in a])
        }
        
        fig = px.bar(
            x=list(alert_types.keys()),
            y=list(alert_types.values()),
            title="Количество оповещений по типам",
            color=list(alert_types.values())
        )
        st.plotly_chart(fig, use_container_width=True)
        
    else:
        st.success("✅ Все в порядке! Активных оповещений нет.")

# Футер
st.markdown("---")
st.markdown("Система управления запасами ресторана • 2024")