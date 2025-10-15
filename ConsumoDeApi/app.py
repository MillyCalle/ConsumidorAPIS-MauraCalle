# ============================================================
# 🌐 PROYECTO: Consumo de API + SQLite + Plotly + Streamlit
# Autor: Maura Calle
# Versión Mejorada con Pantalla Principal
# ============================================================

import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests

# ============================================================
# 🧩 CONFIGURACIÓN GENERAL
# ============================================================

st.set_page_config(
    page_title="API Analytics Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado para mejorar el diseño
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        background-color: #ffffff;
        border-radius: 8px 8px 0px 0px;
        padding: 10px 20px;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1f77b4;
        color: white;
    }
    div[data-testid="stMetricValue"] {
        font-size: 28px;
        font-weight: 700;
    }
    .plot-container {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .ejercicio-card {
        background: white;
        padding: 25px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin-bottom: 20px;
        border-left: 5px solid #1f77b4;
    }
    .ejercicio-title {
        font-size: 20px;
        font-weight: 700;
        color: #1f77b4;
        margin-bottom: 10px;
    }
    .ejercicio-desc {
        color: #666;
        margin-bottom: 15px;
        line-height: 1.6;
    }
    .banner-principal {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 40px;
        border-radius: 15px;
        color: white;
        margin-bottom: 30px;
        text-align: center;
    }
    </style>
""", unsafe_allow_html=True)

API_URL = "https://jsonplaceholder.typicode.com/users"
DB_NAME = "usuarios3.db"

# ============================================================
# 🧩 FUNCIÓN PARA OBTENER DATOS
# ============================================================

@st.cache_data
def obtener_datos_api():
    """Descarga datos desde la API y los guarda en SQLite."""
    try:
        response = requests.get(API_URL, timeout=20)
        response.raise_for_status()
        data = response.json()

        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("DROP TABLE IF EXISTS users")
        cur.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                name TEXT,
                username TEXT,
                email TEXT,
                phone TEXT,
                website TEXT,
                city TEXT,
                company TEXT,
                lat REAL,
                lng REAL
            )
        """)
        for u in data:
            cur.execute("""
                INSERT INTO users (id, name, username, email, phone, website, city, company, lat, lng)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                u["id"], u["name"], u["username"], u["email"], u["phone"],
                u["website"],
                u.get("address", {}).get("city", "Desconocida"),
                u.get("company", {}).get("name", "Sin empresa"),
                float(u.get("address", {}).get("geo", {}).get("lat", 0)),
                float(u.get("address", {}).get("geo", {}).get("lng", 0))
            ))
        conn.commit()
        df = pd.read_sql_query("SELECT * FROM users", conn)
        conn.close()
        return df
    except Exception as e:
        st.error(f"Error al obtener datos: {e}")
        return pd.DataFrame()

# ============================================================
# 🧩 BARRA LATERAL
# ============================================================

with st.sidebar:
    st.markdown("## ⚙️ Panel de Control")
    st.markdown("---")
    
    pagina = st.radio(
        "📍 Navegación",
        ["🏠 Inicio", "📊 Dashboard"],
        index=0
    )
    
    st.markdown("---")
    
    if st.button("🔄 Actualizar Datos", use_container_width=True, type="primary"):
        st.cache_data.clear()
        df = obtener_datos_api()
        st.success("✅ Datos actualizados")
        st.rerun()
    
    st.markdown("---")
    st.markdown("### 📈 Características")
    st.markdown("""
    - 🔍 Análisis de usuarios
    - 📊 6 visualizaciones interactivas
    - 💾 Descarga de gráficos PNG
    - 📥 Exportación de datos CSV
    """)
    
    st.markdown("---")
    st.markdown("### 🔗 Fuente de Datos")
    st.caption("JSONPlaceholder API")
    st.caption("https://jsonplaceholder.typicode.com")

# Cargar datos
df = obtener_datos_api()

if df.empty:
    st.error("⚠️ No se pudieron cargar los datos")
    st.stop()

# ============================================================
# 🧩 PÁGINA DE INICIO
# ============================================================

if pagina == "🏠 Inicio":
    # Banner principal
    st.markdown("""
        <div class="banner-principal">
            <h1 style="margin:0; font-size: 42px;">📊 Análisis de API con Visualización de Datos</h1>
            <p style="font-size: 18px; margin-top: 15px; opacity: 0.9;">
                Aplicación desarrollada para el análisis de datos de usuarios con Streamlit + Plotly
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Mensaje de bienvenida
    st.markdown("""
        <div style="text-align: center; padding: 20px 0;">
            <h2>👋 Bienvenidos A: Análisis de Datos De Maura Calle</h2>
            <p style="color: #666; font-size: 16px;">
                Esta aplicación contiene 6 análisis interactivos con visualizaciones y una sección de gestión de datos.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Contenido con cards
    st.markdown("## 📊 Contenido:")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
            <div class="ejercicio-card">
                <div class="ejercicio-title">📋 Análisis 1: Datos Generales</div>
                <div class="ejercicio-desc">Explora y filtra el dataset completo de usuarios.</div>
                <ul style="color: #666; line-height: 1.8;">
                    <li>Filtros por ciudad y empresa</li>
                    <li>Visualización de tabla completa</li>
                    <li>Exportación a CSV</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
            <div class="ejercicio-card">
                <div class="ejercicio-title">📊 Análisis 2: Longitud de Nombres</div>
                <div class="ejercicio-desc">Analiza la distribución de caracteres en nombres de usuario.</div>
                <ul style="color: #666; line-height: 1.8;">
                    <li>Gráfico de barras interactivo</li>
                    <li>Estadísticas de longitud</li>
                    <li>Comparación visual</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
            <div class="ejercicio-card">
                <div class="ejercicio-title">🥧 Análisis 3: Dominios de Email</div>
                <div class="ejercicio-desc">Visualiza la distribución de proveedores de correo.</div>
                <ul style="color: #666; line-height: 1.8;">
                    <li>Gráfico circular (pie chart)</li>
                    <li>Porcentajes por dominio</li>
                    <li>Detalle de usuarios por proveedor</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div class="ejercicio-card">
                <div class="ejercicio-title">💠 Análisis 4: Correlación de Datos</div>
                <div class="ejercicio-desc">Estudia la relación entre longitud de nombres y usernames.</div>
                <ul style="color: #666; line-height: 1.8;">
                    <li>Gráfico de dispersión</li>
                    <li>Coeficiente de correlación</li>
                    <li>Análisis por ciudad</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
            <div class="ejercicio-card">
                <div class="ejercicio-title">📍 Análisis 5: Usuarios por Ciudad</div>
                <div class="ejercicio-desc">Analiza la distribución geográfica de usuarios.</div>
                <ul style="color: #666; line-height: 1.8;">
                    <li>Gráfico de líneas</li>
                    <li>Comparación entre ciudades</li>
                    <li>Estadísticas de distribución</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
            <div class="ejercicio-card">
                <div class="ejercicio-title">🏢 Análisis 6: Usuarios por Empresa</div>
                <div class="ejercicio-desc">Visualiza la cantidad de usuarios por compañía.</div>
                <ul style="color: #666; line-height: 1.8;">
                    <li>Barras horizontales</li>
                    <li>Detalle de empleados</li>
                    <li>Ubicaciones por empresa</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
    
    # Sección de gestión de datos
    st.markdown("---")
    st.markdown("""
        <div class="ejercicio-card" style="border-left-color: #764ba2;">
            <div class="ejercicio-title" style="color: #764ba2;">📊 Gestión de Datos</div>
            <div class="ejercicio-desc">Accede al dashboard completo con todas las visualizaciones interactivas.</div>
            <p style="color: #666; line-height: 1.6;">
                Crea y administra visualizaciones de datos con análisis estadístico completo.
                Incluye herramientas de filtrado, exportación y análisis avanzado.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Call to action
    st.markdown("<br>", unsafe_allow_html=True)
    st.info("👈 Usa el menú lateral para navegar al Dashboard y comenzar con cualquier análisis")
    
    # Footer de la página de inicio
    st.markdown("---")
    st.markdown("""
        <div style='text-align: center; padding: 20px; color: #666;'>
            <p style='font-size: 14px;'>
                💡 <b>Tip:</b> Todos los gráficos son interactivos y se pueden descargar como imágenes PNG
            </p>
        </div>
    """, unsafe_allow_html=True)

# ============================================================
# 🧩 PÁGINA DEL DASHBOARD
# ============================================================

else:  # pagina == "📊 Dashboard"
    
    # Título del dashboard
    st.markdown("""
        <h1 style='text-align: center; color: #1f77b4; padding: 20px 0;'>
            📊 API Analytics Dashboard
        </h1>
        <p style='text-align: center; color: #666; font-size: 18px; margin-bottom: 30px;'>
            Análisis interactivo de datos con visualizaciones avanzadas
        </p>
    """, unsafe_allow_html=True)
    
    # Métricas principales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("👥 Total Usuarios", len(df))
    
    with col2:
        st.metric("🏙️ Ciudades", df["city"].nunique())
    
    with col3:
        st.metric("🏢 Empresas", df["company"].nunique())
    
    with col4:
        st.metric("📧 Dominios", df["email"].apply(lambda x: x.split("@")[-1]).nunique())
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Pestañas del dashboard
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📋 Datos Generales", 
        "📊 Análisis de Nombres", 
        "🥧 Dominios de Email", 
        "💠 Correlación de Datos", 
        "📍 Usuarios por Ciudad", 
        "🏢 Usuarios por Empresa"
    ])
    
    # ============================================================
    # 🧩 FUNCIONES AUXILIARES
    # ============================================================
    
    def mostrar_grafico(fig, filename, label):
        """Muestra un gráfico y botón de descarga."""
        st.plotly_chart(fig, use_container_width=True)
        
        col1, col2 = st.columns([3, 1])
        with col2:
            try:
                img_bytes = fig.to_image(format="png", scale=2, width=1920, height=1080)
                st.download_button(
                    label=label,
                    data=img_bytes,
                    file_name=filename,
                    mime="image/png",
                    use_container_width=True
                )
            except Exception:
                st.warning("⚠️ Instala Kaleido: `pip install -U kaleido`")
    
    # ============================================================
    # 🧩 TAB 1: DATOS
    # ============================================================
    
    with tab1:
        st.markdown("### 📋 Dataset Completo")
        
        # Filtros interactivos
        col1, col2 = st.columns(2)
        with col1:
            ciudades = ["Todas"] + sorted(df["city"].unique().tolist())
            ciudad_filtro = st.selectbox("🏙️ Filtrar por Ciudad", ciudades)
        
        with col2:
            empresas = ["Todas"] + sorted(df["company"].unique().tolist())
            empresa_filtro = st.selectbox("🏢 Filtrar por Empresa", empresas)
        
        # Aplicar filtros
        df_filtrado = df.copy()
        if ciudad_filtro != "Todas":
            df_filtrado = df_filtrado[df_filtrado["city"] == ciudad_filtro]
        if empresa_filtro != "Todas":
            df_filtrado = df_filtrado[df_filtrado["company"] == empresa_filtro]
        
        st.dataframe(
            df_filtrado[["name", "username", "email", "phone", "city", "company", "website"]], 
            use_container_width=True,
            height=400
        )
        
        col1, col2 = st.columns(2)
        with col1:
            csv = df_filtrado.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Descargar CSV",
                csv,
                "usuarios_filtrados.csv",
                "text/csv",
                use_container_width=True
            )
        
        with col2:
            st.info(f"📊 Mostrando {len(df_filtrado)} de {len(df)} registros")
    
    # ============================================================
    # 🧩 TAB 2: GRÁFICO DE BARRAS
    # ============================================================
    
    with tab2:
        st.markdown("### 📊 Análisis de Longitud de Nombres")
        
        df["len_name"] = df["name"].str.len()
        df_sorted = df.sort_values("len_name", ascending=False)
        
        fig1 = px.bar(
            df_sorted, 
            x="name", 
            y="len_name", 
            text="len_name",
            color="len_name",
            color_continuous_scale="Viridis",
            title="Longitud de Nombres de Usuario (caracteres)",
            labels={"len_name": "Número de Caracteres", "name": "Usuario"}
        )
        
        fig1.update_traces(textposition="outside", textfont_size=12)
        fig1.update_layout(
            showlegend=False,
            height=500,
            xaxis_tickangle=-45,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)"
        )
        
        mostrar_grafico(fig1, "analisis_nombres.png", "💾 Descargar PNG")
        
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📏 Nombre más largo", df_sorted.iloc[0]["name"], f"{df_sorted.iloc[0]['len_name']} caracteres")
        with col2:
            st.metric("📏 Nombre más corto", df_sorted.iloc[-1]["name"], f"{df_sorted.iloc[-1]['len_name']} caracteres")
        with col3:
            st.metric("📊 Promedio", f"{df['len_name'].mean():.1f} caracteres")
    
    # ============================================================
    # 🧩 TAB 3: PIE CHART
    # ============================================================
    
    with tab3:
        st.markdown("### 🥧 Distribución de Dominios de Email")
        
        df["email_domain"] = df["email"].apply(lambda x: x.split("@")[-1] if "@" in x else "Desconocido")
        dominio = df.groupby("email_domain").agg({
            "name": lambda x: ", ".join(x),
            "email": "count"
        }).reset_index()
        dominio.columns = ["Dominio", "Usuarios", "Cantidad"]
        
        fig2 = px.pie(
            dominio, 
            names="Dominio", 
            values="Cantidad",
            title="Distribución de Proveedores de Email",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        
        fig2.update_traces(
            textposition="inside",
            textinfo="percent+label",
            hovertemplate="<b>%{label}</b><br>Usuarios: %{value}<br>Porcentaje: %{percent}<extra></extra>"
        )
        
        fig2.update_layout(height=500)
        
        mostrar_grafico(fig2, "dominios_email.png", "💾 Descargar PNG")
        
        st.markdown("---")
        st.markdown("### 👥 Detalle por Dominio")
        for _, row in dominio.iterrows():
            with st.expander(f"📧 {row['Dominio']} ({row['Cantidad']} usuarios)"):
                st.write(row['Usuarios'])
    
    # ============================================================
    # 🧩 TAB 4: DISPERSIÓN
    # ============================================================
    
    with tab4:
        st.markdown("### 💠 Correlación: Longitud de Nombre vs Username")
        
        df["len_username"] = df["username"].str.len()
        
        fig3 = px.scatter(
            df, 
            x="len_name", 
            y="len_username",
            size="len_name",
            color="city",
            hover_name="name",
            hover_data={
                "username": True,
                "email": True,
                "city": True,
                "company": True,
                "len_name": False,
                "len_username": False
            },
            title="Relación entre Longitud de Nombre y Username",
            labels={
                "len_name": "Longitud del Nombre (caracteres)",
                "len_username": "Longitud del Username (caracteres)",
                "city": "Ciudad"
            },
            color_discrete_sequence=px.colors.qualitative.Plotly
        )
        
        fig3.update_traces(marker=dict(line=dict(width=1, color='white')))
        fig3.update_layout(
            height=550,
            plot_bgcolor="rgba(240,240,240,0.3)",
            paper_bgcolor="rgba(0,0,0,0)"
        )
        
        mostrar_grafico(fig3, "correlacion_nombres.png", "💾 Descargar PNG")
        
        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            correlacion = df[["len_name", "len_username"]].corr().iloc[0, 1]
            st.metric("📈 Coeficiente de Correlación", f"{correlacion:.3f}")
        with col2:
            st.info("💡 Valores cercanos a 1 indican correlación positiva fuerte")
    
    # ============================================================
    # 🧩 TAB 5: GRÁFICO DE LÍNEAS - USUARIOS POR CIUDAD
    # ============================================================
    
    with tab5:
        st.markdown("### 📍 Cantidad de Usuarios por Ciudad")
        st.markdown("Este gráfico muestra cuántos usuarios hay registrados en cada ciudad.")
        
        # Contar usuarios por ciudad
        ciudad_count = df.groupby("city").size().reset_index(name="cantidad")
        ciudad_count = ciudad_count.sort_values("cantidad", ascending=False)
        
        # Crear gráfico de líneas
        fig4 = px.line(
            ciudad_count,
            x="city",
            y="cantidad",
            markers=True,
            title="Distribución de Usuarios por Ciudad",
            labels={"city": "Ciudad", "cantidad": "Número de Usuarios"}
        )
        
        fig4.update_traces(
            line_color='#FF6B6B',
            line_width=3,
            marker=dict(size=12, color='#FF6B6B', line=dict(width=2, color='white'))
        )
        
        fig4.update_layout(
            height=500,
            plot_bgcolor="white",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=True, gridcolor='#E8E8E8'),
            yaxis=dict(showgrid=True, gridcolor='#E8E8E8')
        )
        
        mostrar_grafico(fig4, "usuarios_por_ciudad.png", "💾 Descargar PNG")
        
        st.markdown("---")
        st.markdown("### 📊 Resumen Simple")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("🏙️ Ciudad con más usuarios", ciudad_count.iloc[0]["city"], 
                      f"{ciudad_count.iloc[0]['cantidad']} usuarios")
        with col2:
            st.metric("📊 Promedio por ciudad", f"{ciudad_count['cantidad'].mean():.1f} usuarios")
        with col3:
            st.metric("🏙️ Total de ciudades", len(ciudad_count))
    
    # ============================================================
    # 🧩 TAB 6: GRÁFICO DE BARRAS HORIZONTAL - EMPRESAS
    # ============================================================
    
    with tab6:
        st.markdown("### 🏢 Usuarios por Empresa")
        st.markdown("Visualización simple de cuántos usuarios trabajan en cada empresa.")
        
        # Contar usuarios por empresa
        empresa_count = df.groupby("company").size().reset_index(name="cantidad")
        empresa_count = empresa_count.sort_values("cantidad", ascending=True)
        
        # Crear gráfico de barras horizontales
        fig5 = px.bar(
            empresa_count,
            x="cantidad",
            y="company",
            orientation='h',
            title="Número de Usuarios por Empresa",
            labels={"company": "Empresa", "cantidad": "Cantidad de Usuarios"},
            text="cantidad"
        )
        
        fig5.update_traces(
            marker_color='#4ECDC4',
            textposition='outside',
            textfont_size=12
        )
        
        fig5.update_layout(
            height=600,
            plot_bgcolor="white",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=True, gridcolor='#E8E8E8'),
            yaxis=dict(showgrid=False)
        )
        
        mostrar_grafico(fig5, "usuarios_por_empresa.png", "💾 Descargar PNG")
        
        st.markdown("---")
        st.markdown("### 📋 Detalle de Empresas")
        
        # Mostrar tabla resumen
        empresa_detalle = df.groupby("company").agg({
            "name": lambda x: ", ".join(x),
            "city": lambda x: ", ".join(set(x))
        }).reset_index()
        empresa_detalle.columns = ["Empresa", "Empleados", "Ciudades"]
        empresa_detalle["Total"] = df.groupby("company").size().values
        empresa_detalle = empresa_detalle.sort_values("Total", ascending=False)
        
        for _, row in empresa_detalle.iterrows():
            with st.expander(f"🏢 {row['Empresa']} - {row['Total']} usuarios"):
                st.markdown(f"**👥 Empleados:** {row['Empleados']}")
                st.markdown(f"**📍 Ubicaciones:** {row['Ciudades']}")
        
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("🏆 Empresa más grande", empresa_detalle.iloc[0]["Empresa"], 
                      f"{empresa_detalle.iloc[0]['Total']} usuarios")
        with col2:
            st.metric("📊 Promedio por empresa", f"{empresa_detalle['Total'].mean():.1f} usuarios")
    
    # Footer del dashboard
    st.markdown("---")
    st.markdown("""
        <div style='text-align: center; padding: 20px; color: #666;'>
            <p>✅ <b>Dashboard completado exitosamente</b></p>
            <p>📊 6 visualizaciones interactivas | 💾 Descarga de gráficos PNG | 📥 Exportación CSV</p>
            <p style='font-size: 12px; margin-top: 10px;'>
                Desarrollado con ❤️ usando Streamlit, Plotly y SQLite
            </p>
        </div>
    """, unsafe_allow_html=True)