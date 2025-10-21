import streamlit as st
import sqlite3
import pandas as pd

# --- Configuración general ---
st.set_page_config(page_title="🎉 Lista de Invitados - Aniversario", layout="centered")
st.title("🎊 Gestión de Invitados - Mi Aniversario")

# --- Funciones auxiliares ---
def conectar():
    return sqlite3.connect("invitados.db")

def agregar_invitado(nombre, apellidos, telefono, correo, asistira, acompanantes):
    conn = conectar()
    c = conn.cursor()
    c.execute("INSERT INTO invitados (nombre, apellidos, telefono, correo, asistira, acompanantes) VALUES (?, ?, ?, ?, ?, ?)",
              (nombre, apellidos, telefono, correo, asistira, acompanantes))
    conn.commit()
    conn.close()

def obtener_invitados():
    conn = conectar()
    df = pd.read_sql_query("SELECT * FROM invitados", conn)
    conn.close()
    return df

def eliminar_invitado(id_invitado):
    conn = conectar()
    c = conn.cursor()
    c.execute("DELETE FROM invitados WHERE id = ?", (id_invitado,))
    conn.commit()
    conn.close()

def actualizar_invitado(id_invitado, nombre, apellidos, telefono, correo, asistira, acompanantes):
    conn = conectar()
    c = conn.cursor()
    c.execute("""
        UPDATE invitados 
        SET nombre=?, apellidos=?, telefono=?, correo=?, asistira=?, acompanantes=?
        WHERE id=?
    """, (nombre, apellidos, telefono, correo, asistira, acompanantes, id_invitado))
    conn.commit()
    conn.close()

# --- Navegación ---
menu = st.sidebar.radio("Menú", ["Agregar invitado", "Ver invitados", "Actualizar invitado", "Eliminar invitado"])

# --- Agregar invitado ---
if menu == "Agregar invitado":
    st.subheader("➕ Agregar nuevo invitado")

    with st.form("form_invitado"):
        nombre = st.text_input("Nombre")
        apellidos = st.text_input("Apellidos")
        telefono = st.text_input("Teléfono")
        correo = st.text_input("Correo electrónico")
        asistira = st.selectbox("¿Asistirá?", ["No ha confirmado", "Sí", "No"])
        acompanantes = st.number_input("Número de acompañantes", min_value=0, step=1)
        enviado = st.form_submit_button("Guardar")

        if enviado:
            if nombre and apellidos:
                agregar_invitado(nombre, apellidos, telefono, correo, asistira, acompanantes)
                st.success(f"🎉 Invitado {nombre} {apellidos} agregado correctamente.")
            else:
                st.warning("⚠️ Nombre y apellidos son obligatorios.")

# --- Ver invitados ---
elif menu == "Ver invitados":
    st.subheader("📋 Lista de invitados")
    df = obtener_invitados()
    st.dataframe(df, use_container_width=True)

# --- Actualizar invitado ---
elif menu == "Actualizar invitado":
    st.subheader("✏️ Actualizar información de invitado")

    df = obtener_invitados()
    if len(df) > 0:
        id_sel = st.selectbox("Selecciona el ID del invitado a editar:", df["id"])
        invitado = df[df["id"] == id_sel].iloc[0]

        with st.form("form_actualizar"):
            nombre = st.text_input("Nombre", invitado["nombre"])
            apellidos = st.text_input("Apellidos", invitado["apellidos"])
            telefono = st.text_input("Teléfono", invitado["telefono"])
            correo = st.text_input("Correo electrónico", invitado["correo"])
            asistira = st.selectbox("¿Asistirá?", ["No ha confirmado", "Sí", "No"], index=["No ha confirmado", "Sí", "No"].index(invitado["asistira"]))
            acompanantes = st.number_input("Número de acompañantes", min_value=0, step=1, value=invitado["acompanantes"])
            actualizar = st.form_submit_button("Actualizar")

            if actualizar:
                actualizar_invitado(id_sel, nombre, apellidos, telefono, correo, asistira, acompanantes)
                st.success("✅ Invitado actualizado correctamente.")
    else:
        st.info("No hay invitados registrados aún.")

# --- Eliminar invitado ---
elif menu == "Eliminar invitado":
    st.subheader("🗑️ Eliminar invitado")

    df = obtener_invitados()
    if len(df) > 0:
        id_sel = st.selectbox("Selecciona el ID del invitado a eliminar:", df["id"])
        nombre = df[df["id"] == id_sel]["nombre"].values[0]
        if st.button(f"Eliminar a {nombre}"):
            eliminar_invitado(id_sel)
            st.success(f"❌ Invitado {nombre} eliminado correctamente.")
    else:
        st.info("No hay invitados para eliminar.")
