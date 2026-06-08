#
# 🐾  ANIMALAC — Sistema de Gestión Veterinaria
# Clínica Veterinaria ANIMALAC - Comayagua, Honduras
# Desarrollado con Python + Tkinter + SQLite
#
#
# MÓDULOS PRINCIPALES:
# Login & Usuarios      clase Aplicacion.__init__
# Inicio / Dashboard    iniciar_sesion()
# Propietarios (CRUD)   propietariosf()
# Veterinarios (CRUD)   veterinariosf()
# Mascotas (CRUD)       mascotasf()
# Consultas (CRUD)      consultasf()
# Medicamentos (CRUD)   medicamentosf()
# Recetas (CRUD)        recetasf()
# Reportes + PDF        reportesf()
# Acerca de / Equipo    acerca_def() / equipof()
#
# BASE DE DATOS: clinica_veterinaria.db (SQLite, se crea
# automáticamente en la primera ejecución).
#

# Importamos las librerías a utilizar
from tkinter import *                    # Widgets principales de Tkinter
from tkinter import messagebox as msg    # Cuadros de diálogo (info, warning, error)
from tkinter import ttk, filedialog      # Widgets temáticos (Combobox, Treeview) y diálogo de archivos
import webbrowser                        # Para abrir URLs en el navegador predeterminado
import sqlite3                           # Motor de base de datos local SQLite
from tkinter.ttk import Treeview         # Tabla/árbol de datos (importación explícita)
import os
from PIL import Image, ImageTk   # Para cargar y redimensionar el logo                                # Utilidades del sistema operativo

# Clase principal de la aplicación
class Aplicacion:
    """
    Controlador central de ANIMALAC.
    Gestiona la ventana raíz (login), la conexión a la base de datos
    y todas las ventanas Toplevel del sistema.
    """
    def __init__(self):
        # Creación de la ventana raíz (Login)
        self.root = Tk()
        self.root.title("ANIMALAC — Iniciar Sesión")
        self.root.geometry("640x720+300+10")
        self.root.iconbitmap("logo_animalac.ico")
        self.root.config(bg="LightSkyBlue3")
        self.root.resizable(False, False)
        self.conectarBD()   # Conectar (o crear) la base de datos al iniciar

        # Variables de control para usuario y contraseña
        self.us = StringVar()
        self.pw = StringVar()
        self._pw_visible = False  # Estado del toggle "mostrar contraseña"

        # Título principal de la pantalla de login
        Label(self.root, text="🐾 Veterinaria ANIMALAC",
              bg="LightSkyBlue3", fg="DodgerBlue4",
              font=("Impact", 40)).place(x=30, y=50)

        # Tarjeta/contenedor del formulario de login
        LabelFrame(self.root, text="🔐 Inicio de Sesión",
                   width=500, height=420, bg="DodgerBlue4",
                   fg="white", font=("Impact", 24)).place(x=70, y=160)

        # Campo de usuario
        Label(self.root, text="👤 Usuario", bg="DodgerBlue4", fg="white",
              font=("Impact", 18)).place(x=270, y=215)
        Entry(self.root, width=18, textvariable=self.us,
              font=("Comic Sans MS", 14)).place(x=210, y=260)

        # Campo de contraseña con toggle de visibilidad
        Label(self.root, text="🔑 Contraseña", bg="DodgerBlue4", fg="white",
              font=("Impact", 18)).place(x=245, y=305)
        self.pw_entry = Entry(self.root, width=18, show="*",
                              textvariable=self.pw, font=("Comic Sans MS", 14))
        self.pw_entry.place(x=210, y=350)

        # Botón ojo para mostrar/ocultar contraseña
        self.btn_ojo = Button(self.root, text="👁", font=("Arial", 12),
                              bg="LightSkyBlue3", fg="DodgerBlue4",cursor="hand2",
                              command=self.ojo)
        self.btn_ojo.place(x=400, y=350)

        # Botones de acción en el login
        Button(self.root, text="🚀 Iniciar Sesión",
               bg="LightSkyBlue3", fg="DodgerBlue4",
               font=("Impact", 20), command=self.iniciar_sesion).place(x=210, y=420)
        
        Button(self.root, text="👤 Crear usuario",
               bg="LightSkyBlue3", fg="DodgerBlue4",
               font=("Impact", 20), command=self.crear_usuario).place(x=211, y=490)
        
        # Botón de soporte / ayuda (abre página web)
        Button(self.root, text="🆘 Ayuda / Soporte",
               bg="LightSkyBlue3", fg="DodgerBlue4",
               font=("Impact", 16),
               command=self.mostrar_ayuda).place(x=230, y=600)





        # Colocar logo en la pantalla de login
        self._cargar_logo(self.root, x_pos=22, y_pos=40)

        # Bucle principal de eventos de Tkinter
        self.root.mainloop()

    # Gestión de ventanas Toplevel (anti-duplicados)
    # Estos métodos aseguran que no se abra más de una instancia
    # de la misma ventana secundaria al mismo tiempo.
    def ventana_toplevel_abierta(self, name):
        if not hasattr(self, '_toplevels'):
            self._toplevels = {}
        win = self._toplevels.get(name)
        if win and win.winfo_exists():
            try:
                win.lift()
                win.focus_force()
            except Exception:
                pass
            return True
        if name in self._toplevels:
            del self._toplevels[name]
        return False

    def _register_toplevel(self, name, win):
        """Registra una ventana Toplevel en el diccionario interno y
        enlaza su evento de cierre para limpiar la referencia."""
        if not hasattr(self, '_toplevels'):
            self._toplevels = {}
        self._toplevels[name] = win
        try:
            win.protocol('WM_DELETE_WINDOW', lambda n=name, w=win: self._on_close_toplevel(n, w))
        except Exception:
            pass

    def _on_close_toplevel(self, name, win):
        """Callback que se ejecuta al cerrar una ventana Toplevel;
        la destruye y elimina su referencia del diccionario."""
        try:
            win.destroy()
        except Exception:
            pass
        if hasattr(self, '_toplevels') and name in self._toplevels:
            del self._toplevels[name]

    # Método de autenticación de usuario
    def iniciar_sesion(self):
        usuario = self.us.get()
        contraseña = self.pw.get()


        if usuario=="" or contraseña=="":
            msg.showwarning("Advertencia", "Debe ingresar ambos campos")

        else:
            self.cursor.execute(f"SELECT * FROM usuarios WHERE nombre='{usuario}' AND contraseña='{contraseña}'")
            resultado = self.cursor.fetchone()

            if resultado:
                msg.showinfo("Inicio de sesión", "Inicio de sesión exitoso")
                self.usuario_actual = usuario  # Guardar usuario como atributo
                self.pw.set("")
                self.us.set("") 

                if self.ventana_toplevel_abierta("inicio"):
                    return

                self.inicio = Toplevel(self.root)
                self._register_toplevel('inicio', self.inicio)
                self.inicio.title("Inicio")
                self.inicio.geometry("1280x720+0+0")
                self.inicio.iconbitmap("logo_animalac.ico")
                self.inicio.config(bg="LightSkyBlue3")

                # Creación del Menú principal de navegación
                menubar1 = Menu(self.inicio)
                self.inicio.config(menu=menubar1)
                op1 = Menu(menubar1)
                op2 = Menu(menubar1)
                op3 = Menu(menubar1)

                menubar1.add_cascade(label="Menú", menu=op1)
                op1.add_command(label="Inicio", command=self.irinicio)

                menubar1.add_cascade(label="Gestión", menu=op2)
                op2.add_command(label="Propietarios", command=self.propietariosf)
                op2.add_command(label="Veterinarios", command=self.veterinariosf)
                op2.add_command(label="Mascotas", command=self.mascotasf)
                op2.add_command(label="Consultas", command=self.consultasf)
                op2.add_command(label="Medicamentos", command=self.medicamentosf)
                op2.add_command(label="Recetas", command=self.recetasf)

                menubar1.add_cascade(label="Sistema", menu=op3)
                op3.add_command(label="Reportes", command=self.reportesf)
                op3.add_command(label="Acerca de", command=self.acerca_def)
                op3.add_command(label="Equipo", command=self.equipof)
                op3.add_separator()
                op3.add_command(label="Salir", command=self.salir)

                # Consultas SQL para poblar el dashboard
                # Últimas 3 consultas médicas realizadas
                ulconsultas = self.cursor.execute(
                    "SELECT m.nombre, c.fecha, v.nombre "
                    "FROM consultas c "
                    "JOIN mascotas m ON c.id_mascota = m.id_mascota "
                    "JOIN veterinarios v ON c.id_veterinario = v.id_veterinario "
                    "ORDER BY c.fecha DESC LIMIT 3"
                ).fetchall()

                # Conteo de mascotas agrupadas por especie
                mascxespecie = self.cursor.execute(
                    "SELECT especie, COUNT(*) FROM mascotas GROUP BY especie"
                ).fetchall()

                # Medicamentos con stock crítico (menos de 10 unidades)
                self.medicamentos_criticos = self.cursor.execute(
                    "SELECT nombre, stock, precio_unitario FROM medicamentos WHERE stock < 10"
                ).fetchall()

                # Contadores para las tarjetas KPI del dashboard
                mascotas=self.cursor.execute("SELECT COUNT(*) FROM mascotas").fetchone()[0]
                consultas=self.cursor.execute("SELECT COUNT(*) FROM consultas").fetchone()[0]
                stockbajo=self.cursor.execute("SELECT COUNT(*) FROM medicamentos WHERE stock<10").fetchone()[0]
                veterinarios=self.cursor.execute("SELECT COUNT(*) FROM veterinarios").fetchone()[0]

                # Título del dashboard
                Label(self.inicio, text="🏥 Bienvenido a la Veterinaria ANIMALAC", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 38)).place(x=120, y=20)

                # Tarjetas KPI (indicadores clave)
                # Primer bloque
                LabelFrame(self.inicio, width=210, height=90, bg="DodgerBlue4",text="🐾 Mascotas",fg="ivory2",font=("Impact", 15)).place(x=170, y=100)
                self.numMascotas = Label(self.inicio, text=str(mascotas), bg="DodgerBlue4", fg="white", font=("Impact", 30, "bold"))
                self.numMascotas.place(x=260, y=134)

                # Segundo bloque
                LabelFrame(self.inicio, width=210, height=90, text="📅 Consultas", fg="ivory2",font=("Impact", 15),bg="DodgerBlue4").place(x=410, y=100)
                self.numConsultas = Label(self.inicio, text=str(consultas), bg="DodgerBlue4", fg="white", font=("Impact", 30, "bold"))
                self.numConsultas.place(x=500, y=134)

                # Tercer bloque
                LabelFrame(self.inicio, width=210, text="⚠️ Stock bajo",height=90,fg="ivory2",font=("Impact", 15), bg="DodgerBlue4").place(x=650, y=100)
                self.numStockBajo = Label(self.inicio, text=str(stockbajo), bg="DodgerBlue4", fg="white", font=("Impact", 30, "bold"))
                self.numStockBajo.place(x=740, y=134)

                # Cuarto bloque
                LabelFrame(self.inicio, text="🩺 Veterinarios", width=210, fg="ivory2",font=("Impact", 15), height=90, bg="DodgerBlue4").place(x=890, y=100)
                self.numVeterinarios = Label(self.inicio, text=str(veterinarios), bg="DodgerBlue4", fg="white", font=("Impact", 30, "bold"))
                self.numVeterinarios.place(x=980, y=134)

                #Treeview de últimas consultas médicas
                self.frame_tabla = LabelFrame(self.inicio, text="📅 Últimas consultas", bg="light steel blue", fg="DodgerBlue4", font=("Impact", 15))
                self.frame_tabla.place(x=120, y=220, width=500, height=200)
                self.tree = Treeview(self.frame_tabla, columns=("mascota", "fecha", "veterinario"), show="headings")
                self.tree.column("mascota", width=150); self.tree.column("fecha", width=100); self.tree.column("veterinario", width=150)
                self.tree.heading("mascota", text="Mascota"); self.tree.heading("fecha", text="Fecha"); self.tree.heading("veterinario", text="Veterinario")
                for fila in ulconsultas:
                    self.tree.insert("", "end", values=fila)
                self.tree.place(x=5, y=5, width=485, height=160)

                #Treeview de medicamentos con stock crítico
                self.f_meds = LabelFrame(self.inicio, text="💊 Medicamentos críticos", bg="light steel blue", fg="DodgerBlue4", font=("Impact", 15))
                self.f_meds.place(x=670, y=220, width=490, height=200)
                self.tree_meds = Treeview(self.f_meds, columns=("med", "stock", "precio unitario"), show="headings")
                self.tree_meds.column("med", width=150); self.tree_meds.column("stock", width=80); self.tree_meds.column("precio unitario", width=100)
                self.tree_meds.heading("med", text="Medicamento"); self.tree_meds.heading("stock", text="Stock"); self.tree_meds.heading("precio unitario", text="Precio Unitario")
                for fila in self.medicamentos_criticos:
                    self.tree_meds.insert("", "end", values=fila)
                self.tree_meds.place(x=5, y=5, width=475, height=160)

                #Treeview de mascotas agrupadas por especie
                self.f_especies = LabelFrame(self.inicio, text="🐾 Mascotas por especie", bg="light steel blue", fg="DodgerBlue4", font=("Impact", 15))
                self.f_especies.place(x=120, y=440, width=500, height=200)
                self.tree_especies = Treeview(self.f_especies, columns=("especie", "cantidad"), show="headings")
                self.tree_especies.heading("especie", text="Especie")
                self.tree_especies.heading("cantidad", text="Cantidad")
                self.tree_especies.column("especie", width=180)
                self.tree_especies.column("cantidad", width=100)
                self.tree_especies.place(x=5, y=5, width=485, height=160)
                for fila in mascxespecie:
                    self.tree_especies.insert("", "end", values=fila)
                

                #Botones de acceso rápido a los módulos principales
                self.f_accesos = LabelFrame(self.inicio, text="⚡ Accesos rápidos", bg="light steel blue", fg="DodgerBlue4", font=("Impact", 15))
                self.f_accesos.place(x=670, y=440, width=490, height=200)
                Button(self.f_accesos, text="🐾 Registrar mascota", command=self.mascotasf, width=63, height=2).place(x=20, y=20)
                Button(self.f_accesos, text="📅 Nueva consulta", command=self.consultasf, width=63, height=2).place(x=20, y=70)
                Button(self.f_accesos, text="📊 Ver reportes", command=self.reportesf, width=63, height=2).place(x=20, y=120)

                # Barra superior: usuario activo y botón de cerrar sesión
                Button(self.inicio, text="🚪 Cerrar sesión", command=self.cerrars, bg="brown4", fg="white", font=("Impact", 12)).place(x=1140, y=60)

                self._cargar_logo(self.inicio, x_pos=100, y_pos=10)  # Logo alineado con el título
                self.admin = Label(self.inicio, text=f"{self.usuario_actual}", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 15))
                self.admin.place(x=1140, y=20)
        
            else:
                msg.showerror("Error", "Credenciales incorrectas")

    #
    # MÓDULO: PROPIETARIOS
    # Permite registrar, editar, listar y eliminar los dueños
    # de las mascotas atendidas en la clínica.
    #
    def propietariosf(self): 
        if self.ventana_toplevel_abierta("propietarios"):
            return
        self.propietarios = Toplevel(self.root)
        self._register_toplevel('propietarios', self.propietarios)
        self.propietarios.title("Propietarios")
        self.propietarios.geometry("1280x720+0+0")
        self.propietarios.iconbitmap("logo_animalac.ico")
        self.propietarios.config(bg="LightSkyBlue3")
        # Creación del Menú de navegación

        menubar1 = Menu(self.propietarios)
        self.propietarios.config(menu=menubar1)
        op1 = Menu(menubar1)
        op2 = Menu(menubar1)
        op3 = Menu(menubar1)

        menubar1.add_cascade(label="Menú", menu=op1)
        op1.add_command(label="Inicio", command=self.irinicio)

        menubar1.add_cascade(label="Gestión", menu=op2)
        op2.add_command(label="Propietarios", command=self.propietariosf)
        op2.add_command(label="Veterinarios", command=self.veterinariosf)
        op2.add_command(label="Mascotas", command=self.mascotasf)
        op2.add_command(label="Consultas", command=self.consultasf)
        op2.add_command(label="Medicamentos", command=self.medicamentosf)
        op2.add_command(label="Recetas", command=self.recetasf)

        menubar1.add_cascade(label="Sistema", menu=op3)
        op3.add_command(label="Reportes", command=self.reportesf)
        op3.add_command(label="Acerca de", command=self.acerca_def)
        op3.add_command(label="Equipo", command=self.equipof)
        op3.add_separator()
        op3.add_command(label="Salir", command=self.salir)

        #Creación de la etiqueta de bienvenida
        Label(self.propietarios, text="👤 Gestión de Propietarios", font=("Impact",48), fg="DodgerBlue4", bg="LightSkyBlue3").place(x=60, y=25)

        #Creación del LabelFrame para registrar/editar medicamentos
        self.lblframe_propietarios = LabelFrame(self.propietarios, text="📋 Registrar / Editar Propietario", font=("Impact", 20), 
                                   fg="DodgerBlue4", bg="light steel blue", width=1150, height=210)
        self.lblframe_propietarios.place(x=60, y=135)

        #Creación de Labels
        Label(self.lblframe_propietarios, text="🆔 ID:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=20, y=20)
        Label(self.lblframe_propietarios, text="👤 Nombre:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=170, y=20)
        Label(self.lblframe_propietarios, text="📞 Teléfono:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=465, y=20)
        Label(self.lblframe_propietarios, text="🏠 Dirección:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=710, y=20)

        #Creación de Entry para ingresar datos de los propietarios
        self.entry_id = Entry(self.lblframe_propietarios, font=("Comic Sans MS", 14), width=10)
        self.entry_id.place(x=20, y=60)
        self.entry_nombre = Entry(self.lblframe_propietarios, font=("Comic Sans MS", 14), width=22)
        self.entry_nombre.place(x=170, y=60)
        self.entry_telefono = Entry(self.lblframe_propietarios, font=("Comic Sans MS", 14), width=18)
        self.entry_telefono.place(x=465, y=60)
        self.entry_direccion = Entry(self.lblframe_propietarios, font=("Comic Sans MS", 14), width=34)
        self.entry_direccion.place(x=710, y=60)

        #Creación de botones
        self.btn_guardar = Button(self.lblframe_propietarios, text="💾Guardar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.guardarprop)
        self.btn_guardar.place(x=180, y=110)
        self.btn_editar = Button(self.lblframe_propietarios, text="✏️Actualizar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.actualizarprop)
        self.btn_editar.place(x=380, y=110)
        self.btn_limpiar = Button(self.lblframe_propietarios, text="🧹Limpiar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.limpiarprop)
        self.btn_limpiar.place(x=580, y=110)
        self.btn_eliminar = Button(self.lblframe_propietarios, text="🗑️Eliminar", font=("Impact", 16), 
                                   fg="white", bg="brown4", width=12, command=self.eliminarprop)
        self.btn_eliminar.place(x=780, y=110)

        #Creación del LabelFrame para mostrar propietarios registrados
        self.lblframe_propietarios_registrados = LabelFrame(self.propietarios, text="📋 Lista de Propietarios", font=("Impact", 20), 
                                   fg="DodgerBlue4", bg="light steel blue", width=1150, height=250)
        self.lblframe_propietarios_registrados.place(x=60, y=365)
        
        #Creación del Treeview para mostrar los propietarios registrados
        # (tabla interactiva con columnas ID, Nombre, Teléfono, Dirección)
        self.tree_propietarios = ttk.Treeview(self.lblframe_propietarios_registrados, columns=("ID", "Nombre", "Teléfono", "Dirección"), show="headings", height=8)
        self.tree_propietarios.heading("ID", text="ID")
        self.tree_propietarios.heading("Nombre", text="Nombre")
        self.tree_propietarios.heading("Teléfono", text="Teléfono")
        self.tree_propietarios.heading("Dirección", text="Dirección")
        self.tree_propietarios.column("ID", width=60)
        self.tree_propietarios.column("Nombre", width=330)
        self.tree_propietarios.column("Teléfono", width=330)
        self.tree_propietarios.column("Dirección", width=380)
        self.tree_propietarios.place(x=25, y=10)

        self.recargar_propietarios()



        Button(self.propietarios, text="🚪 Cerrar sesión", command=self.cerrars, bg="brown4", fg="white", font=("Impact", 12)).place(x=1140, y=60)

        self._cargar_logo(self.propietarios, y_pos=25)  # Logo alineado con el título
        Label(self.propietarios, text=f"{self.usuario_actual}", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 15)).place(x=1140, y=20)
        
    # Guardar nuevo propietario en la BD
    def guardarprop(self):
        id=self.entry_id.get()
        nombre=self.entry_nombre.get() 
        telefono=self.entry_telefono.get()
        direccion=self.entry_direccion.get()

        if id=="" or nombre=="" or telefono=="" or direccion=="":
            msg.showwarning("Advertencia", "Debe completar todos los campos")
            self.propietarios.focus_force()

        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.propietarios.focus_force()

        elif self.cursor.execute(f"SELECT * FROM propietarios WHERE id_propietario='{id}'").fetchone():
            msg.showwarning("Advertencia", "Ya existe un propietario con ese ID")
            self.propietarios.focus_force()

        else:
            self.cursor.execute(f"INSERT INTO propietarios (id_propietario, nombre, telefono, direccion) VALUES ('{id}', '{nombre}', '{telefono}', '{direccion}')")
            self.conexion.commit()
            self.tree_propietarios.insert("", "end", values=(id, nombre, telefono, direccion))
            msg.showinfo("Éxito", "Propietario registrado exitosamente")
            self.propietarios.focus_force()
            self.recargar_propietarios()
            self.entry_id.delete(0, END)
            self.entry_nombre.delete(0, END)
            self.entry_telefono.delete(0, END)
            self.entry_direccion.delete(0, END)
    
    # Actualizar datos de un propietario existente
    def actualizarprop (self):
        id=self.entry_id.get()

        if id=="":
            msg.showwarning("Advertencia", "Debe ingresar el ID del propietario a actualizar")
            self.propietarios.focus_force()

        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.propietarios.focus_force()

        elif not self.cursor.execute(f"SELECT * FROM propietarios WHERE id_propietario='{id}'").fetchone():
            msg.showwarning("Advertencia", "No existe un propietario con ese ID")
            self.propietarios.focus_force()

        
        else:
            nombre=self.entry_nombre.get() 
            telefono=self.entry_telefono.get()
            direccion=self.entry_direccion.get()

            if nombre=="" or telefono=="" or direccion=="":
                msg.showwarning("Advertencia", "Debe completar todos los campos")
                self.propietarios.focus_force()
            else:
                self.cursor.execute(f"UPDATE propietarios SET nombre='{nombre}', telefono='{telefono}', direccion='{direccion}' WHERE id_propietario='{id}'")
                self.conexion.commit()
                self.recargar_propietarios()
                msg.showinfo("Éxito", "Propietario actualizado exitosamente")
                self.propietarios.focus_force()
                self.entry_id.delete(0, END)
                self.entry_nombre.delete(0, END)
                self.entry_telefono.delete(0, END)
                self.entry_direccion.delete(0, END)

    # Limpiar campos del formulario de propietarios
    def limpiarprop (self):
        self.entry_id.delete(0, END)
        self.entry_nombre.delete(0, END)
        self.entry_telefono.delete(0, END)
        self.entry_direccion.delete(0, END)
        self.propietarios.focus_force()

        for item in self.tree_propietarios.get_children():
            self.tree_propietarios.delete(item)
        registros = self.cursor.execute("SELECT id_propietario, nombre, telefono, direccion FROM propietarios").fetchall()
        for fila in registros:
            self.tree_propietarios.insert("", "end", values=fila)
    
    # Eliminar propietario de la BD (con confirmación)
    def eliminarprop (self):
        id=self.entry_id.get()

        if id=="":
            msg.showwarning("Advertencia", "Debe ingresar el ID del propietario a eliminar")
            self.propietarios.focus_force()
        
        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.propietarios.focus_force()

        elif not self.cursor.execute(f"SELECT * FROM propietarios WHERE id_propietario='{id}'").fetchone():
            msg.showwarning("Advertencia", "No existe un propietario con ese ID")
            self.propietarios.focus_force()
        
        else:
            if msg.askyesno("Confirmación", "¿Está seguro que desea eliminar este propietario?"):
                self.cursor.execute(f"DELETE FROM propietarios WHERE id_propietario='{id}'")
                self.conexion.commit()
                msg.showinfo("Éxito", "Propietario eliminado exitosamente")
                self.entry_id.delete(0, END)
                self.entry_nombre.delete(0, END)
                self.entry_telefono.delete(0, END)
                self.entry_direccion.delete(0, END)
                self.propietarios.focus_force()
                # Recargar treeview
                for item in self.tree_propietarios.get_children():
                    self.tree_propietarios.delete(item)
                registros = self.cursor.execute("SELECT id_propietario, nombre, telefono, direccion FROM propietarios").fetchall()
                for fila in registros:
                    self.tree_propietarios.insert("", "end", values=fila)
            else:
                msg.showinfo("Cancelado", "Eliminación cancelada")
                self.propietarios.focus_force()

    # Recargar el Treeview de propietarios desde la BD
    def recargar_propietarios(self):
        for item in self.tree_propietarios.get_children():
            self.tree_propietarios.delete(item)
        registros = self.cursor.execute("SELECT id_propietario, nombre, telefono, direccion FROM propietarios").fetchall()
        for fila in registros:
            self.tree_propietarios.insert("", "end", values=fila)

    #
    # MÓDULO: VETERINARIOS
    # Gestión del personal médico de la clínica.
    #
    def veterinariosf(self): 
        if self.ventana_toplevel_abierta("veterinarios"):
            return
        self.veterinarios = Toplevel(self.root)
        self._register_toplevel('veterinarios', self.veterinarios)
        self.veterinarios.title("Veterinarios")
        self.veterinarios.geometry("1280x720+0+0")
        self.veterinarios.iconbitmap("logo_animalac.ico")
        self.veterinarios.config(bg="LightSkyBlue3")

        #Creación del Menú
        menubar1 = Menu(self.veterinarios)
        self.veterinarios.config(menu=menubar1)
        op1 = Menu(menubar1)
        op2 = Menu(menubar1)
        op3 = Menu(menubar1)

        menubar1.add_cascade(label="Menú", menu=op1)
        op1.add_command(label="Inicio", command=self.irinicio)

        menubar1.add_cascade(label="Gestión", menu=op2)
        op2.add_command(label="Propietarios", command=self.propietariosf)
        op2.add_command(label="Veterinarios", command=self.veterinariosf)
        op2.add_command(label="Mascotas", command=self.mascotasf)
        op2.add_command(label="Consultas", command=self.consultasf)
        op2.add_command(label="Medicamentos", command=self.medicamentosf)
        op2.add_command(label="Recetas", command=self.recetasf)

        menubar1.add_cascade(label="Sistema", menu=op3)
        op3.add_command(label="Reportes", command=self.reportesf)
        op3.add_command(label="Acerca de", command=self.acerca_def)
        op3.add_command(label="Equipo", command=self.equipof)
        op3.add_separator()
        op3.add_command(label="Salir", command=self.salir)

        #Creación de la etiqueta de bienvenida
        Label(self.veterinarios, text="🩺 Gestión de Veterinarios", font=("Impact",48), fg="DodgerBlue4", bg="LightSkyBlue3").place(x=60, y=25)

        #Creación del LabelFrame para registrar/editar veterinarios
        self.lblframe_veterinarios = LabelFrame(self.veterinarios, text="🩺 Registrar/Editar Veterinarios", font=("Impact", 20), 
                                   fg="DodgerBlue4", bg="light steel blue", width=1150, height=210)
        self.lblframe_veterinarios.place(x=60, y=135)

        #Creación de Labels
        Label(self.lblframe_veterinarios, text="🆔 ID:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=20, y=20)
        Label(self.lblframe_veterinarios, text="👤 Nombre:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=170, y=20)
        Label(self.lblframe_veterinarios, text="⚕️ Especialidad:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=465, y=20)
        Label(self.lblframe_veterinarios, text="📞 Teléfono:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=805, y=20)

        #Creación de Entry para ingresar datos de los veterinarios
        self.entry_id = Entry(self.lblframe_veterinarios, font=("Comic Sans MS", 14), width=10)
        self.entry_id.place(x=20, y=60)
        self.entry_nombre = Entry(self.lblframe_veterinarios, font=("Comic Sans MS", 14), width=22)
        self.entry_nombre.place(x=170, y=60)
        self.entry_especialidad = Entry(self.lblframe_veterinarios, font=("Comic Sans MS", 14), width=26)
        self.entry_especialidad.place(x=465, y=60)
        self.entry_telefono = Entry(self.lblframe_veterinarios, font=("Comic Sans MS", 14), width=26)
        self.entry_telefono.place(x=805, y=60)

        #Creación de botones
        self.btn_guardar = Button(self.lblframe_veterinarios, text="💾Guardar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.guardarvet)
        self.btn_guardar.place(x=180, y=110)
        self.btn_editar = Button(self.lblframe_veterinarios, text="✏️Actualizar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.actualizarvet)
        self.btn_editar.place(x=380, y=110)
        self.btn_limpiar = Button(self.lblframe_veterinarios, text="🧹Limpiar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.limpiarvet)
        self.btn_limpiar.place(x=580, y=110)
        self.btn_eliminar = Button(self.lblframe_veterinarios, text="🗑️Eliminar", font=("Impact", 16), 
                                   fg="white", bg="brown4", width=12, command=self.eliminarvet)
        self.btn_eliminar.place(x=780, y=110)

        #Creación del LabelFrame para mostrar veterinarios registrados
        self.lblframe_veterinarios_registrados = LabelFrame(self.veterinarios, text="🩺 Lista de Veterinarios", font=("Impact", 20), 
                                   fg="DodgerBlue4", bg="light steel blue", width=1150, height=250)
        self.lblframe_veterinarios_registrados.place(x=60, y=365)
        
        #Creación del Treeview para mostrar los veterinarios registrados
        self.tree_veterinarios = ttk.Treeview(self.lblframe_veterinarios_registrados, columns=("ID", "Nombre", "Especialidad", "Teléfono"), show="headings", height=8)
        self.tree_veterinarios.heading("ID", text="ID")
        self.tree_veterinarios.heading("Nombre", text="Nombre")
        self.tree_veterinarios.heading("Especialidad", text="Especialidad")
        self.tree_veterinarios.heading("Teléfono", text="Teléfono")
        self.tree_veterinarios.column("ID", width=60)
        self.tree_veterinarios.column("Nombre", width=330)
        self.tree_veterinarios.column("Especialidad", width=330)
        self.tree_veterinarios.column("Teléfono", width=380)
        self.tree_veterinarios.place(x=25, y=10)

        self.recargar_veterinarios()

        Button(self.veterinarios, text="🚪 Cerrar sesión", command=self.cerrars, bg="brown4", fg="white", font=("Impact", 12)).place(x=1140, y=60)

        self._cargar_logo(self.veterinarios, y_pos=25)  # Logo alineado con el título
        Label(self.veterinarios, text=f"{self.usuario_actual}", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 15)).place(x=1140, y=20)

    # Guardar nuevo veterinario en la BD
    def guardarvet(self):
        id=self.entry_id.get()
        nombre=self.entry_nombre.get() 
        especialidad=self.entry_especialidad.get()
        telefono=self.entry_telefono.get()

        if id=="" or nombre=="" or telefono=="" or especialidad=="":
            msg.showwarning("Advertencia", "Debe completar todos los campos")
            self.veterinarios.focus_force()

        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.veterinarios.focus_force()

        elif self.cursor.execute(f"SELECT * FROM veterinarios WHERE id_veterinario='{id}'").fetchone():
            msg.showwarning("Advertencia", "Ya existe un veterinario con ese ID")
        else:
            self.cursor.execute(f"INSERT INTO veterinarios (id_veterinario, nombre, especialidad, telefono) VALUES ('{id}', '{nombre}', '{especialidad}', '{telefono}')")
            self.conexion.commit()
            self.tree_veterinarios.insert("", "end", values=(id, nombre, especialidad, telefono))
            msg.showinfo("Éxito", "Veterinario registrado exitosamente")
            self.recargar_veterinarios()
            self.entry_id.delete(0, END)
            self.entry_nombre.delete(0, END)
            self.entry_telefono.delete(0, END)
            self.entry_especialidad.delete(0, END)
            self.veterinarios.focus_force()
    
    # Limpiar campos del formulario de veterinarios
    def limpiarvet (self):
        self.entry_id.delete(0, END)
        self.entry_nombre.delete(0, END)
        self.entry_telefono.delete(0, END)
        self.entry_especialidad.delete(0, END)
        self.veterinarios.focus_force()

    # Actualizar datos de un veterinario existente
    def actualizarvet (self):
        id=self.entry_id.get()

        if id=="":
            msg.showwarning("Advertencia", "Debe ingresar el ID del veterinario a actualizar")
        
        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.veterinarios.focus_force()

        elif not self.cursor.execute(f"SELECT * FROM veterinarios WHERE id_veterinario='{id}'").fetchone():
            msg.showwarning("Advertencia", "No existe un veterinario con ese ID")
        
        else:
            nombre=self.entry_nombre.get() 
            telefono=self.entry_telefono.get()
            especialidad=self.entry_especialidad.get()

            if nombre=="" or telefono=="" or especialidad=="":
                msg.showwarning("Advertencia", "Debe completar todos los campos")
                self.veterinarios.focus_force()
            else:
                self.cursor.execute(f"UPDATE veterinarios SET nombre='{nombre}', especialidad='{especialidad}', telefono='{telefono}' WHERE id_veterinario='{id}'")
                self.conexion.commit()
                self.recargar_veterinarios()
                msg.showinfo("Éxito", "Veterinario actualizado exitosamente")
                self.veterinarios.focus_force()
                self.entry_id.delete(0, END)
                self.entry_nombre.delete(0, END)
                self.entry_telefono.delete(0, END)
                self.entry_especialidad.delete(0, END)

    # Eliminar veterinario de la BD (con confirmación)
    def eliminarvet (self):
        id=self.entry_id.get()

        if id=="":
            msg.showwarning("Advertencia", "Debe ingresar el ID del veterinario a eliminar")
            self.veterinarios.focus_force()
        
        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.veterinarios.focus_force()

        elif not self.cursor.execute(f"SELECT * FROM veterinarios WHERE id_veterinario='{id}'").fetchone():
            msg.showwarning("Advertencia", "No existe un veterinario con ese ID")
            self.veterinarios.focus_force()
        
        else:
            if msg.askyesno("Confirmación", "¿Está seguro que desea eliminar este veterinario?"):
                self.cursor.execute(f"DELETE FROM veterinarios WHERE id_veterinario='{id}'")
                self.conexion.commit()
                msg.showinfo("Éxito", "Veterinario eliminado exitosamente")
                self.entry_id.delete(0, END)
                self.entry_nombre.delete(0, END)
                self.entry_telefono.delete(0, END)
                self.entry_especialidad.delete(0, END)
                self.recargar_veterinarios()
                self.veterinarios.focus_force()
                
            else:
                msg.showinfo("Cancelado", "Eliminación cancelada")
                self.propietarios.focus_force()

    # Recargar el Treeview de veterinarios desde la BD
    def recargar_veterinarios(self):
        for item in self.tree_veterinarios.get_children():
            self.tree_veterinarios.delete(item)
        registros = self.cursor.execute("SELECT id_veterinario, nombre, especialidad, telefono  FROM veterinarios").fetchall()
        for fila in registros:
            self.tree_veterinarios.insert("", "end", values=fila)

    #
    # MÓDULO: MASCOTAS
    # Registro y gestión de los pacientes de la clínica.
    # Cada mascota pertenece a un propietario (FK).
    #
    def mascotasf(self): 
        if self.ventana_toplevel_abierta("mascotas"):
            return
        self.mascotas=Toplevel(self.root)
        self._register_toplevel('mascotas', self.mascotas)
        self.mascotas.title("Mascotas")
        self.mascotas.geometry("1280x720+0+0")
        self.mascotas.iconbitmap("logo_animalac.ico")
        self.mascotas.config(bg="LightSkyBlue3")

        #Creación del Menú
        menubar1 = Menu(self.mascotas)
        self.mascotas.config(menu=menubar1)
        op1 = Menu(menubar1)
        op2 = Menu(menubar1)
        op3 = Menu(menubar1)

        menubar1.add_cascade(label="Menú", menu=op1)
        op1.add_command(label="Inicio", command=self.irinicio)

        menubar1.add_cascade(label="Gestión", menu=op2)
        op2.add_command(label="Propietarios", command=self.propietariosf)
        op2.add_command(label="Veterinarios", command=self.veterinariosf)
        op2.add_command(label="Mascotas", command=self.mascotasf)
        op2.add_command(label="Consultas", command=self.consultasf)
        op2.add_command(label="Medicamentos", command=self.medicamentosf)
        op2.add_command(label="Recetas", command=self.recetasf)

        menubar1.add_cascade(label="Sistema", menu=op3)
        op3.add_command(label="Reportes", command=self.reportesf)
        op3.add_command(label="Acerca de", command=self.acerca_def)
        op3.add_command(label="Equipo", command=self.equipof)
        op3.add_separator()
        op3.add_command(label="Salir", command=self.salir)

        #Creación de la etiqueta de bienvenida
        Label(self.mascotas, text="🐾 Gestión de Mascotas", font=("Impact",48), fg="DodgerBlue4", bg="LightSkyBlue3").place(x=60, y=25)

        #Creación del LabelFrame para registrar/editar mascotas
        self.lblframe_mascotas = LabelFrame(self.mascotas, text="🐾 Registrar/Editar Mascotas", font=("Impact", 20), 
                                   fg="DodgerBlue4", bg="light steel blue", width=1150, height=340)
        self.lblframe_mascotas.place(x=60, y=135)

        #Creación de Labels
        Label(self.lblframe_mascotas, text="🆔 ID:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=20, y=20)
        Label(self.lblframe_mascotas, text="🐾 Nombre:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=170, y=20)
        Label(self.lblframe_mascotas, text="🦎 Especie:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=460, y=20)
        Label(self.lblframe_mascotas, text="🐩 Raza:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=690, y=20)
        Label(self.lblframe_mascotas, text="🎂 Edad:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=970, y=20)
        Label(self.lblframe_mascotas, text="⚖️ Peso (kg):", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=170, y=130)
        Label(self.lblframe_mascotas, text="👤 Propietario:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=570, y=130)

        #Creación de Entry para ingresar datos de las mascotas
        self.entry_id = Entry(self.lblframe_mascotas, font=("Comic Sans MS", 14), width=8)
        self.entry_id.place(x=20, y=60)

        self.entry_nombre = Entry(self.lblframe_mascotas, font=("Comic Sans MS", 14), width=20)
        self.entry_nombre.place(x=170, y=60)

        self.cmbox_especie = ttk.Combobox(self.lblframe_mascotas, values=["Perro", "Gato", "Ave", "Reptil", "Otro"], font=("Comic Sans MS", 14), width=15)
        self.cmbox_especie.place(x=460, y=60)

        self.entry_raza = Entry(self.lblframe_mascotas, font=("Comic Sans MS", 14), width=20)
        self.entry_raza.place(x=690, y=60)

        self.entry_edad = Entry(self.lblframe_mascotas, font=("Comic Sans MS", 14), width=8)
        self.entry_edad.place(x=970, y=60)

        self.entry_peso = Entry(self.lblframe_mascotas, font=("Comic Sans MS", 14), width=26)
        self.entry_peso.place(x=170, y=170)

        self.cmbox_propietario = ttk.Combobox(self.lblframe_mascotas, font=("Comic Sans MS", 14), width=26)
        self.cmbox_propietario['values'] = [str(fila[0]) for fila in self.cursor.execute(
        "SELECT id_propietario FROM propietarios"
        ).fetchall()]
        self.cmbox_propietario.place(x=570, y=170)
        #Creación de botones
        self.btn_guardar = Button(self.lblframe_mascotas, text="💾Guardar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.guardarmasc)
        self.btn_guardar.place(x=180, y=230)
        self.btn_editar = Button(self.lblframe_mascotas, text="✏️Actualizar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.actualizarmasc)
        self.btn_editar.place(x=380, y=230)
        self.btn_limpiar = Button(self.lblframe_mascotas, text="🧹Limpiar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.limpiarmasc)
        self.btn_limpiar.place(x=580, y=230)
        self.btn_eliminar = Button(self.lblframe_mascotas, text="🗑️Eliminar", font=("Impact", 16), 
                                   fg="white", bg="brown4", width=12, command=self.eliminarmasc)
        self.btn_eliminar.place(x=780, y=230)

        # Creación del LabelFrame para mostrar mascotas registradas
        self.lblframe_mascotas_registradas = LabelFrame(self.mascotas, text="📋 Lista de Mascotas", font=("Impact", 20), fg="DodgerBlue4", bg="light steel blue", width=1150, height=150)
        self.lblframe_mascotas_registradas.place(x=60, y=500)
        
        #Creación del Treeview para mostrar las mascotas registradas
        self.tree_mascotas = ttk.Treeview(self.lblframe_mascotas_registradas, columns=("ID", "Nombre", "Especie", "Raza", "Edad", "Peso", "Propietario"), show="headings", height=3)
        self.tree_mascotas.heading("ID", text="ID")
        self.tree_mascotas.heading("Nombre", text="Nombre")
        self.tree_mascotas.heading("Especie", text="Especie")
        self.tree_mascotas.heading("Raza", text="Raza")
        self.tree_mascotas.heading("Edad", text="Edad")
        self.tree_mascotas.heading("Peso", text="Peso")
        self.tree_mascotas.heading("Propietario", text="Propietario")
        self.tree_mascotas.column("ID", width=40)
        self.tree_mascotas.column("Nombre", width=180)
        self.tree_mascotas.column("Especie", width=175)
        self.tree_mascotas.column("Raza", width=175)
        self.tree_mascotas.column("Edad", width=175)
        self.tree_mascotas.column("Peso", width=175)
        self.tree_mascotas.column("Propietario", width=175)
        self.tree_mascotas.place(x=25, y=10)

        Button(self.mascotas, text="🚪 Cerrar sesión", command=self.cerrars, bg="brown4", fg="white", font=("Impact", 12)).place(x=1140, y=60)

        self._cargar_logo(self.mascotas, y_pos=25)  # Logo alineado con el título
        Label(self.mascotas, text=f"{self.usuario_actual}", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 15)).place(x=1140, y=20)

        self.recargar_mascotas()       

    # Guardar nueva mascota en la BD
    def guardarmasc(self):
        if not hasattr(self, 'entry_id') or self.entry_id is None:
            msg.showerror("Error", "Campo ID no disponible. Abra la ventana de Mascotas.")
            return

        id=self.entry_id.get()
        nombre=self.entry_nombre.get() 
        especie=self.cmbox_especie.get()
        raza=self.entry_raza.get()
        edad=self.entry_edad.get()
        peso=self.entry_peso.get()
        propietario=self.cmbox_propietario.get()


        if id=="" or nombre=="" or especie=="" or propietario=="" or raza=="" or edad=="" or peso=="":
            msg.showwarning("Advertencia", "Debe completar todos los campos")
            self.mascotas.focus_force()

        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.mascotas.focus_force()

        elif not self._validar_combo(especie, self.cmbox_especie['values'], "Especie"):
            self.mascotas.focus_force()

        elif not self._es_entero(edad):
            msg.showwarning("Advertencia", "El campo Edad debe ser un valor numérico entero")
            self.mascotas.focus_force()

        elif not self._es_real(peso):
            msg.showwarning("Advertencia", "El campo Peso debe ser un valor numérico")
            self.mascotas.focus_force()

        elif not self._validar_combo(propietario, self.cmbox_propietario['values'], "Propietario"):
            self.mascotas.focus_force()

        elif self.cursor.execute(f"SELECT * FROM mascotas WHERE id_mascota='{id}'").fetchone():
            msg.showwarning("Advertencia", "Ya existe un mascota con ese ID")
            self.mascotas.focus_force()

        else:
            self.cursor.execute(f"INSERT INTO mascotas (id_mascota, nombre, especie, raza, edad, peso, id_propietario) VALUES ('{id}', '{nombre}', '{especie}', '{raza}', '{edad}', '{peso}', '{propietario}')")
            self.conexion.commit()
            self.tree_mascotas.insert("", "end", values=(id, nombre, especie, raza, edad, peso, propietario))
            msg.showinfo("Éxito", "Mascota registrada exitosamente")
            self.recargar_mascotas()
            self.mascotas.focus_force()
            self.entry_id.delete(0, END)
            self.entry_nombre.delete(0, END)
            self.cmbox_especie.delete(0, END)
            self.entry_raza.delete(0, END)
            self.entry_edad.delete(0, END)
            self.entry_peso.delete(0, END)
            self.cmbox_propietario.delete(0, END)

    # Limpiar campos del formulario de mascotas
    def limpiarmasc (self):
        self.entry_id.delete(0, END)
        self.entry_nombre.delete(0, END)
        self.cmbox_especie.delete(0, END)
        self.entry_raza.delete(0, END)
        self.entry_edad.delete(0, END)
        self.entry_peso.delete(0, END)
        self.cmbox_propietario.delete(0, END)
        self.mascotas.focus_force()

    # Actualizar datos de una mascota existente
    def actualizarmasc (self):
        id=self.entry_id.get()

        if id=="":
            msg.showwarning("Advertencia", "Debe ingresar el ID de la mascota a actualizar")
        
        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.mascotas.focus_force()

        elif not self.cursor.execute(f"SELECT * FROM mascotas WHERE id_mascota='{id}'").fetchone():
            msg.showwarning("Advertencia", "No existe una mascota con ese ID")
        
        else:
            id=self.entry_id.get()
            nombre=self.entry_nombre.get() 
            especie=self.cmbox_especie.get()
            raza=self.entry_raza.get()
            edad=self.entry_edad.get()
            peso=self.entry_peso.get()
            propietario=self.cmbox_propietario.get()

            if id=="" or nombre=="" or especie=="" or propietario=="" or raza=="" or edad=="" or peso=="":
                msg.showwarning("Advertencia", "Debe completar todos los campos")
                self.mascotas.focus_force()
            elif not self._validar_combo(especie, self.cmbox_especie['values'], "Especie"):
                self.mascotas.focus_force()
            elif not self._es_entero(edad):
                msg.showwarning("Advertencia", "El campo Edad debe ser un valor numérico entero")
                self.mascotas.focus_force()
            elif not self._es_real(peso):
                msg.showwarning("Advertencia", "El campo Peso debe ser un valor numérico")
                self.mascotas.focus_force()
            elif not self._validar_combo(propietario, self.cmbox_propietario['values'], "Propietario"):
                self.mascotas.focus_force()
            else:
                self.cursor.execute(f"UPDATE mascotas SET nombre='{nombre}', especie='{especie}', raza='{raza}', edad='{edad}', peso='{peso}', id_propietario='{propietario}' WHERE id_mascota='{id}'")
                self.conexion.commit()
                self.recargar_mascotas()
                msg.showinfo("Éxito", "Mascota actualizada exitosamente")
                self.mascotas.focus_force()
                self.entry_id.delete(0, END)
                self.entry_nombre.delete(0, END)
                self.cmbox_especie.delete(0, END)
                self.entry_raza.delete(0, END)
                self.entry_edad.delete(0, END)
                self.entry_peso.delete(0, END)
                self.cmbox_propietario.delete(0, END)

    # Eliminar mascota de la BD (con confirmación)
    def eliminarmasc (self):
        id=self.entry_id.get()

        if id=="":
            msg.showwarning("Advertencia", "Debe ingresar el ID de la mascota a eliminar")
            self.mascotas.focus_force()
        
        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.mascotas.focus_force()
        
        elif not self.cursor.execute(f"SELECT * FROM mascotas WHERE id_mascota='{id}'").fetchone():
            msg.showwarning("Advertencia", "No existe una mascota con ese ID")
            self.mascotas.focus_force()
        
        else:
            if msg.askyesno("Confirmación", "¿Está seguro que desea eliminar esta mascota?"):
                self.cursor.execute(f"DELETE FROM mascotas WHERE id_mascota='{id}'")
                self.conexion.commit()
                msg.showinfo("Éxito", "Mascota eliminado exitosamente")
                self.entry_id.delete(0, END)
                self.entry_nombre.delete(0, END)
                self.cmbox_especie.delete(0, END)
                self.entry_raza.delete(0, END)
                self.entry_edad.delete(0, END)
                self.entry_peso.delete(0, END)
                self.cmbox_propietario.delete(0, END)
                self.recargar_mascotas()
                self.mascotas.focus_force()
                
            else:
                msg.showinfo("Cancelado", "Eliminación cancelada")
                self.mascotas.focus_force()

    # Recargar el Treeview de mascotas desde la BD
    def recargar_mascotas(self):
        for item in self.tree_mascotas.get_children():
            self.tree_mascotas.delete(item)
        registros = self.cursor.execute("SELECT id_mascota, nombre, especie, raza, edad, peso, id_propietario FROM mascotas").fetchall()
        for fila in registros:
            self.tree_mascotas.insert("", "end", values=fila)

    #
    # MÓDULO: CONSULTAS MÉDICAS
    # Registro de cada visita/cita de una mascota con un
    # veterinario. Incluye fecha, motivo, diagnóstico y costo.
    #
    def consultasf(self): 
        if self.ventana_toplevel_abierta("consultas"):
            return
        self.consultas = Toplevel(self.root)
        self._register_toplevel('consultas', self.consultas)
        self.consultas.title("Consultas")
        self.consultas.geometry("1280x720+0+0")
        self.consultas.iconbitmap("logo_animalac.ico")
        self.consultas.config(bg="LightSkyBlue3")

        #Creación del Menú
        menubar1 = Menu(self.consultas)
        self.consultas.config(menu=menubar1)
        op1 = Menu(menubar1)
        op2 = Menu(menubar1)
        op3 = Menu(menubar1)

        menubar1.add_cascade(label="Menú", menu=op1)
        op1.add_command(label="Inicio", command=self.irinicio)

        menubar1.add_cascade(label="Gestión", menu=op2)
        op2.add_command(label="Propietarios", command=self.propietariosf)
        op2.add_command(label="Veterinarios", command=self.veterinariosf)
        op2.add_command(label="Mascotas", command=self.mascotasf)
        op2.add_command(label="Consultas", command=self.consultasf)
        op2.add_command(label="Medicamentos", command=self.medicamentosf)
        op2.add_command(label="Recetas", command=self.recetasf)

        menubar1.add_cascade(label="Sistema", menu=op3)
        op3.add_command(label="Reportes", command=self.reportesf)
        op3.add_command(label="Acerca de", command=self.acerca_def)
        op3.add_command(label="Equipo", command=self.equipof)
        op3.add_separator()
        op3.add_command(label="Salir", command=self.salir)

        Label(self.consultas, text="📅 Consultas Médicas", font=("Impact",48), fg="DodgerBlue4", bg="LightSkyBlue3").place(x=60, y=40)

        #Creación del LabelFrame para registrar/editar consultas
        self.lblframe_consulta = LabelFrame(self.consultas, text="📋 Registrar / Editar Consulta", font=("Impact", 20), 
                                   fg="DodgerBlue4", bg="light steel blue", width=1080, height=300)
        self.lblframe_consulta.place(x=60, y=150)

        #Creación de Labels
        Label(self.lblframe_consulta, text="🆔 ID:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=20, y=20)
        Label(self.lblframe_consulta, text="📅 Fecha:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=220, y=20)
        Label(self.lblframe_consulta, text="🐾 Mascota:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=420, y=20)
        Label(self.lblframe_consulta, text="👨‍⚕️ Veterinario:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=620, y=20)
        Label(self.lblframe_consulta, text="💰 Costo:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=820, y=20)
        Label(self.lblframe_consulta, text="💬 Motivo:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=20, y=110)
        Label(self.lblframe_consulta, text="🔍 Diagnóstico:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=620, y=110)



        #Creación de Entry para ingresar datos de la consulta
        self.entry_id_consulta = Entry(self.lblframe_consulta, font=("Comic Sans MS", 14), width=14)
        self.entry_id_consulta.place(x=20, y=60)

        self.entry_fecha = Entry(self.lblframe_consulta, font=("Comic Sans MS", 14), width=14)
        self.entry_fecha.place(x=220, y=60)

        ids_mascotas = [str(fila[0]) for fila in self.cursor.execute("SELECT id_mascota FROM mascotas").fetchall()]
        self.cmbox_mascota = ttk.Combobox(self.lblframe_consulta, font=("Comic Sans MS", 14), width=14, values=ids_mascotas)
        self.cmbox_mascota.place(x=420, y=60)

        ids_veterinarios = [str(fila[0]) for fila in self.cursor.execute("SELECT id_veterinario FROM veterinarios").fetchall()]
        self.cmbox_veterinario = ttk.Combobox(self.lblframe_consulta, font=("Comic Sans MS", 14), width=14, values=ids_veterinarios)
        self.cmbox_veterinario.place(x=620, y=60)

        self.entry_costo = Entry(self.lblframe_consulta, font=("Comic Sans MS", 14), width=19)
        self.entry_costo.place(x=820, y=60)

        self.entry_motivo = Entry(self.lblframe_consulta, font=("Comic Sans MS", 14), width=48)
        self.entry_motivo.place(x=20, y=150)

        self.entry_diagnostico = Entry(self.lblframe_consulta, font=("Comic Sans MS", 14), width=36)
        self.entry_diagnostico.place(x=620, y=150)

        #Creación de botones
        self.btn_guardar = Button(self.lblframe_consulta, text="💾Guardar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.guardarcons)
        self.btn_guardar.place(x=160, y=200)
        self.btn_editar = Button(self.lblframe_consulta, text="✏️Editar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.actualizarcons)
        self.btn_editar.place(x=360, y=200)
        self.btn_limpiar = Button(self.lblframe_consulta, text="🧹Limpiar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.limpiarcons)
        self.btn_limpiar.place(x=560, y=200)
        self.btn_eliminar = Button(self.lblframe_consulta, text="🗑️Eliminar", font=("Impact", 16), 
                                   fg="white", bg="brown4", width=12, command=self.eliminarcons)
        self.btn_eliminar.place(x=760, y=200)

        #Creación del LabelFrame para mostrar consultas registradas
        self.lblframe_consultas_registradas = LabelFrame(self.consultas, text="📋 Consultas Registradas", font=("Impact", 20), 
                                   fg="DodgerBlue4", bg="light steel blue", width=1080, height=200)
        self.lblframe_consultas_registradas.place(x=60, y=480)
        
        #Creación del Treeview para mostrar las consultas registradas
        self.tree_consultas = ttk.Treeview(self.lblframe_consultas_registradas, columns=("ID", "Fecha", "Mascota", 
                                        "Veterinario", "Costo", "Motivo", "Diagnóstico"), show="headings", height=5)
        self.tree_consultas.heading("ID", text="ID")
        self.tree_consultas.heading("Fecha", text="Fecha")
        self.tree_consultas.heading("Mascota", text="Mascota")
        self.tree_consultas.heading("Veterinario", text="Veterinario")
        self.tree_consultas.heading("Costo", text="Costo")
        self.tree_consultas.heading("Motivo", text="Motivo")
        self.tree_consultas.heading("Diagnóstico", text="Diagnóstico")
        self.tree_consultas.column("ID", width=50)
        self.tree_consultas.column("Fecha", width=100)
        self.tree_consultas.column("Mascota", width=150)
        self.tree_consultas.column("Veterinario", width=150)
        self.tree_consultas.column("Costo", width=100)
        self.tree_consultas.column("Motivo", width=300)
        self.tree_consultas.column("Diagnóstico", width=200)
        self.tree_consultas.place(x=10, y=10)

        Button(self.consultas, text="🚪 Cerrar sesión", command=self.cerrars, bg="brown4", fg="white", font=("Impact", 12)).place(x=1140, y=60)

        self._cargar_logo(self.consultas, y_pos=40)  # Logo alineado con el título
        Label(self.consultas, text=f"{self.usuario_actual}", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 15)).place(x=1140, y=20)

        self.recargar_consulta()

    # Limpiar campos del formulario de consultas
    def limpiarcons(self):
        self.entry_id_consulta.delete(0, END)
        self.entry_fecha.delete(0, END)
        self.cmbox_mascota.delete(0, END)
        self.cmbox_veterinario.delete(0, END)
        self.entry_costo.delete(0, END)
        self.entry_motivo.delete(0, END)
        self.entry_diagnostico.delete(0, END)
        self.consultas.focus_force()

    # Guardar nueva consulta médica en la BD
    def guardarcons(self):
        id=self.entry_id_consulta.get()
        fecha=self.entry_fecha.get() 
        mascota=self.cmbox_mascota.get()
        veterinario=self.cmbox_veterinario.get()
        costo=self.entry_costo.get()
        motivo=self.entry_motivo.get()
        diagnostico=self.entry_diagnostico.get()


        if id=="" or fecha=="" or mascota=="" or veterinario=="" or costo=="" or motivo=="" or diagnostico=="":
            msg.showwarning("Advertencia", "Debe completar todos los campos")
            self.consultas.focus_force()

        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.consultas.focus_force()

        elif not self._validar_combo(mascota, self.cmbox_mascota['values'], "Mascota"):
            self.consultas.focus_force()

        elif not self._validar_combo(veterinario, self.cmbox_veterinario['values'], "Veterinario"):
            self.consultas.focus_force()

        elif not self._es_real(costo):
            msg.showwarning("Advertencia", "El campo Costo debe ser un valor numérico")
            self.consultas.focus_force()

        elif self.cursor.execute(f"SELECT * FROM consultas WHERE id_consulta='{id}'").fetchone():
            msg.showwarning("Advertencia", "Ya existe una consulta con ese ID")
            self.consultas.focus_force()

        else:
            self.cursor.execute(f"INSERT INTO consultas (id_consulta, fecha, id_mascota, id_veterinario, costo, motivo, diagnostico) VALUES ('{id}', '{fecha}', '{mascota}', '{veterinario}', '{costo}', '{motivo}', '{diagnostico}')")
            self.conexion.commit()
            self.tree_consultas.insert("", "end", values=(id, fecha, mascota, veterinario, costo, motivo, diagnostico))
            msg.showinfo("Éxito", "Consulta registrada exitosamente")
            self.consultas.focus_force()
            self.entry_id_consulta.delete(0, END)
            self.entry_fecha.delete(0, END)
            self.cmbox_mascota.delete(0, END)
            self.cmbox_veterinario.delete(0, END)
            self.entry_costo.delete(0, END)
            self.entry_motivo.delete(0, END)
            self.entry_diagnostico.delete(0, END)

            self.recargar_consulta()

    # Actualizar datos de una consulta existente
    def actualizarcons(self):
        id=self.entry_id_consulta.get()

        if id=="":
            msg.showwarning("Advertencia", "Debe ingresar el ID de la consulta a actualizar")
            self.consultas.focus_force()
        
        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.consultas.focus_force()

        elif not self.cursor.execute(f"SELECT * FROM consultas WHERE id_consulta='{id}'").fetchone():
            msg.showwarning("Advertencia", "No existe una consulta con ese ID")
            self.consultas.focus_force()

        else:
            id=self.entry_id_consulta.get()
            fecha=self.entry_fecha.get() 
            mascota=self.cmbox_mascota.get()
            veterinario=self.cmbox_veterinario.get()
            costo=self.entry_costo.get()
            motivo=self.entry_motivo.get()
            diagnostico=self.entry_diagnostico.get()

            if id=="" or fecha=="" or mascota=="" or veterinario=="" or costo=="" or motivo=="" or diagnostico=="":
                msg.showwarning("Advertencia", "Debe completar todos los campos")
                self.consultas.focus_force()
            elif not self._validar_combo(mascota, self.cmbox_mascota['values'], "Mascota"):
                self.consultas.focus_force()
            elif not self._validar_combo(veterinario, self.cmbox_veterinario['values'], "Veterinario"):
                self.consultas.focus_force()
            elif not self._es_real(costo):
                msg.showwarning("Advertencia", "El campo Costo debe ser un valor numérico")
                self.consultas.focus_force()
            else:
                self.cursor.execute(f"UPDATE consultas SET fecha='{fecha}', motivo='{motivo}', diagnostico='{diagnostico}', costo='{costo}', id_mascota='{mascota}', id_veterinario='{veterinario}' WHERE id_consulta='{id}'")
                self.conexion.commit()
                self.recargar_consulta()
                msg.showinfo("Éxito", "Consulta actualizada exitosamente")
                self.recargar_consulta()
                self.consultas.focus_force()
                self.entry_id_consulta.delete(0, END)
                self.entry_fecha.delete(0, END)
                self.cmbox_mascota.delete(0, END)
                self.cmbox_veterinario.delete(0, END)
                self.entry_costo.delete(0, END)
                self.entry_motivo.delete(0, END)
                self.entry_diagnostico.delete(0, END)

    # Eliminar consulta de la BD (con confirmación)
    def eliminarcons(self):
        id=self.entry_id_consulta.get()

        if id=="":
            msg.showwarning("Advertencia", "Debe ingresar el ID de la consulta a eliminar")
            self.consultas.focus_force()
        
        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.consultas.focus_force()
        
        elif not self.cursor.execute(f"SELECT * FROM consultas WHERE id_consulta='{id}'").fetchone():
            msg.showwarning("Advertencia", "No existe una consulta con ese ID")
            self.consultas.focus_force()
        
        else:
            if msg.askyesno("Confirmación", "¿Está seguro que desea eliminar esta consulta?"):
                self.cursor.execute(f"DELETE FROM consultas WHERE id_consulta='{id}'")
                self.conexion.commit()
                msg.showinfo("Éxito", "Consulta eliminada exitosamente")
                self.recargar_consulta()
                self.consultas.focus_force()
                self.entry_id_consulta.delete(0, END)
                self.entry_fecha.delete(0, END)
                self.cmbox_mascota.delete(0, END)
                self.cmbox_veterinario.delete(0, END)
                self.entry_costo.delete(0, END)
                self.entry_motivo.delete(0, END)
                self.entry_diagnostico.delete(0, END)
                
            else:
                msg.showinfo("Cancelado", "Eliminación cancelada")
                self.consultas.focus_force()

    # Recargar el Treeview de consultas desde la BD
    def recargar_consulta(self):
        for item in self.tree_consultas.get_children():
            self.tree_consultas.delete(item)
        registros = self.cursor.execute("SELECT id_consulta, fecha, id_mascota, id_veterinario, costo, motivo, diagnostico FROM consultas").fetchall()
        for fila in registros:
            self.tree_consultas.insert("", "end", values=fila)

    #
    # MÓDULO: MEDICAMENTOS (INVENTARIO)
    # Control del stock de medicamentos disponibles en la
    # clínica. Alerta cuando el stock es menor a 10 unidades.
    #
    def medicamentosf(self):
        if self.ventana_toplevel_abierta("medicamentos"):
            return
        self.medicamentos = Toplevel(self.root)
        self._register_toplevel('medicamentos', self.medicamentos)
        self.medicamentos.title("Medicamentos")
        self.medicamentos.geometry("1280x720+0+0")
        self.medicamentos.iconbitmap("logo_animalac.ico")
        self.medicamentos.config(bg="LightSkyBlue3")

        #Creación del Menú
        menubar1 = Menu(self.medicamentos)
        self.medicamentos.config(menu=menubar1)
        op1 = Menu(menubar1)
        op2 = Menu(menubar1)
        op3 = Menu(menubar1)

        menubar1.add_cascade(label="Menú", menu=op1)
        op1.add_command(label="Inicio", command=self.irinicio)

        menubar1.add_cascade(label="Gestión", menu=op2)
        op2.add_command(label="Propietarios", command=self.propietariosf)
        op2.add_command(label="Veterinarios", command=self.veterinariosf)
        op2.add_command(label="Mascotas", command=self.mascotasf)
        op2.add_command(label="Consultas", command=self.consultasf)
        op2.add_command(label="Medicamentos", command=self.medicamentosf)
        op2.add_command(label="Recetas", command=self.recetasf)

        menubar1.add_cascade(label="Sistema", menu=op3)
        op3.add_command(label="Reportes", command=self.reportesf)
        op3.add_command(label="Acerca de", command=self.acerca_def)
        op3.add_command(label="Equipo", command=self.equipof)
        op3.add_separator()
        op3.add_command(label="Salir", command=self.salir)

        #Creación de la etiqueta de bienvenida
        Label(self.medicamentos, text="💊 Inventario de Medicamentos", font=("Impact",48), fg="DodgerBlue4", bg="LightSkyBlue3").place(x=60, y=40)

        #Creación del LabelFrame para registrar/editar medicamentos
        self.lblframe_medicamento = LabelFrame(self.medicamentos, text="💊 Registrar/Editar Medicamento", font=("Impact", 20), 
                                   fg="DodgerBlue4", bg="light steel blue", width=1080, height=210)
        self.lblframe_medicamento.place(x=60, y=150)

        #Creación de Labels
        Label(self.lblframe_medicamento, text="🆔 ID:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=20, y=20)
        Label(self.lblframe_medicamento, text="💊 Nombre:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=140, y=20)
        Label(self.lblframe_medicamento, text="📦 Unidad:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=440, y=20)
        Label(self.lblframe_medicamento, text="💰 Precio:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=670, y=20)
        Label(self.lblframe_medicamento, text="📦 Stock:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=925, y=20)

        #Creación de Entry para ingresar datos de los medicamentos
        self.entry_id = Entry(self.lblframe_medicamento, font=("Comic Sans MS", 14), width=8)
        self.entry_id.place(x=20, y=60)
        self.entry_nombre = Entry(self.lblframe_medicamento, font=("Comic Sans MS", 14), width=24)
        self.entry_nombre.place(x=140, y=60)
        self.entry_unidad = Entry(self.lblframe_medicamento, font=("Comic Sans MS", 14), width=18)
        self.entry_unidad.place(x=440, y=60)
        self.entry_precio = Entry(self.lblframe_medicamento, font=("Comic Sans MS", 14), width=18)
        self.entry_precio.place(x=670, y=60)
        self.entry_stock = Entry(self.lblframe_medicamento, font=("Comic Sans MS", 14), width=10)
        self.entry_stock.place(x=925, y=60)

        #Creación de botones
        self.btn_guardar = Button(self.lblframe_medicamento, text="💾Guardar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.guardarmedi)
        self.btn_guardar.place(x=160, y=110)
        self.btn_editar = Button(self.lblframe_medicamento, text="🔄Actualizar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.actualizarmedi)
        self.btn_editar.place(x=360, y=110)
        self.btn_limpiar = Button(self.lblframe_medicamento, text="🧹Limpiar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.limpiarmedi)
        self.btn_limpiar.place(x=560, y=110)
        self.btn_eliminar = Button(self.lblframe_medicamento, text="🗑️Eliminar", font=("Impact", 16), 
                                   fg="white", bg="brown4", width=12, command=self.eliminarmedi)
        self.btn_eliminar.place(x=760, y=110)

        #Creación del LabelFrame para mostrar medicamentos registrados
        self.lblframe_medicamentos_registrados = LabelFrame(self.medicamentos, text="📋 Lista de Medicamentos", font=("Impact", 20), 
                                   fg="DodgerBlue4", bg="light steel blue", width=1080, height=305)
        self.lblframe_medicamentos_registrados.place(x=60, y=380)
        
        #Creación del Treeview para mostrar los medicamentos registrados
        self.tree_medicamentos = ttk.Treeview(self.lblframe_medicamentos_registrados, columns=("ID", "Nombre", "Unidad", "Precio", "Stock"), show="headings", height=11)
        self.tree_medicamentos.heading("ID", text="ID")
        self.tree_medicamentos.heading("Nombre", text="Nombre")
        self.tree_medicamentos.heading("Unidad", text="Unidad")
        self.tree_medicamentos.heading("Precio", text="Precio")
        self.tree_medicamentos.heading("Stock", text="Stock")
        self.tree_medicamentos.column("ID", width=50)
        self.tree_medicamentos.column("Nombre", width=400)
        self.tree_medicamentos.column("Unidad", width=250)
        self.tree_medicamentos.column("Precio", width=200)
        self.tree_medicamentos.column("Stock", width=150)
        self.tree_medicamentos.place(x=10, y=10)

        self.recargar_medicamentos()    

        Button(self.medicamentos, text="🚪 Cerrar sesión", command=self.cerrars, bg="brown4", fg="white", font=("Impact", 12)).place(x=1140, y=60)

        self._cargar_logo(self.medicamentos, y_pos=40)  # Logo alineado con el título
        Label(self.medicamentos, text=f"{self.usuario_actual}", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 15)).place(x=1140, y=20)
    
    # Recargar el Treeview de medicamentos desde la BD
    def recargar_medicamentos(self):
        for item in self.tree_medicamentos.get_children():
            self.tree_medicamentos.delete(item)
        registros = self.cursor.execute("SELECT id_medicamento, nombre, unidad, precio_unitario, stock FROM medicamentos").fetchall()
        for fila in registros:
            self.tree_medicamentos.insert("", "end", values=fila)
    
    # Guardar nuevo medicamento en la BD
    def guardarmedi(self):
        id=self.entry_id.get()
        nombre=self.entry_nombre.get() 
        unidad=self.entry_unidad.get()
        precio=self.entry_precio.get()
        stock=self.entry_stock.get()


        if id=="" or nombre=="" or unidad=="" or precio=="" or stock=="":
            msg.showwarning("Advertencia", "Debe completar todos los campos")
            self.medicamentos.focus_force()

        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.medicamentos.focus_force()

        elif not self._es_real(precio):
            msg.showwarning("Advertencia", "El campo Precio debe ser un valor numérico")
            self.medicamentos.focus_force()

        elif not self._es_entero(stock):
            msg.showwarning("Advertencia", "El campo Stock debe ser un valor numérico entero")
            self.medicamentos.focus_force()

        elif self.cursor.execute(f"SELECT * FROM medicamentos WHERE id_medicamento='{id}'").fetchone():
            msg.showwarning("Advertencia", "Ya existe un medicamento con ese ID")
            self.medicamentos.focus_force()

        else:
            self.cursor.execute(f"INSERT INTO medicamentos (id_medicamento, nombre, unidad, precio_unitario, stock) VALUES ('{id}', '{nombre}', '{unidad}', '{precio}', '{stock}')")
            self.conexion.commit()
            self.tree_medicamentos.insert("", "end", values=(id, nombre, unidad, precio, stock))
            msg.showinfo("Éxito", "Medicamento registrado exitosamente")
            self.medicamentos.focus_force()
            self.entry_id.delete(0, END)
            self.entry_nombre.delete(0, END)
            self.entry_unidad.delete(0, END)
            self.entry_precio.delete(0, END)
            self.entry_stock.delete(0, END)

            self.recargar_medicamentos()

    # Limpiar campos del formulario de medicamentos
    def limpiarmedi(self):
        self.medicamentos.focus_force()
        self.entry_id.delete(0, END)
        self.entry_nombre.delete(0, END)
        self.entry_unidad.delete(0, END)
        self.entry_precio.delete(0, END)
        self.entry_stock.delete(0, END)

        self.recargar_medicamentos()

    # Eliminar medicamento de la BD (con confirmación)
    def eliminarmedi(self):
        id=self.entry_id.get()

        if id=="":
            msg.showwarning("Advertencia", "Debe ingresar el ID del medicamento a eliminar")
            self.medicamentos.focus_force()
        
        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.medicamentos.focus_force()
        
        elif not self.cursor.execute(f"SELECT * FROM medicamentos WHERE id_medicamento='{id}'").fetchone():
            msg.showwarning("Advertencia", "No existe un medicamentos con ese ID")
            self.medicamentos.focus_force()
        
        else:
            if msg.askyesno("Confirmación", "¿Está seguro que desea eliminar este medicamento?"):
                self.cursor.execute(f"DELETE FROM medicamentos WHERE id_medicamento='{id}'")
                self.conexion.commit()
                msg.showinfo("Éxito", "Medicamento eliminado exitosamente")
                self.medicamentos.focus_force()
                self.entry_id.delete(0, END)
                self.entry_nombre.delete(0, END)
                self.entry_unidad.delete(0, END)
                self.entry_precio.delete(0, END)
                self.entry_stock.delete(0, END)

                self.recargar_medicamentos()
                
            else:
                msg.showinfo("Cancelado", "Eliminación cancelada")
                self.medicamentos.focus_force()

    # Actualizar datos de un medicamento existente
    def actualizarmedi(self):
        id=self.entry_id.get()

        if id=="":
            msg.showwarning("Advertencia", "Debe ingresar el ID del medicamento a actualizar")
            self.medicamentos.focus_force()
        
        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.medicamentos.focus_force()
        
        elif not self.cursor.execute(f"SELECT * FROM medicamentos WHERE id_medicamento='{id}'").fetchone():
            msg.showwarning("Advertencia", "No existe un medicamento con ese ID")
            self.medicamentos.focus_force()

        else:
            id=self.entry_id.get()
            nombre=self.entry_nombre.get() 
            unidad=self.entry_unidad.get()
            precio=self.entry_precio.get()
            stock=self.entry_stock.get()

            if id=="" or nombre=="" or unidad=="" or precio=="" or stock=="":
                msg.showwarning("Advertencia", "Debe completar todos los campos")
                self.medicamentos.focus_force()
            elif not self._es_real(precio):
                msg.showwarning("Advertencia", "El campo Precio debe ser un valor numérico")
                self.medicamentos.focus_force()
            elif not self._es_entero(stock):
                msg.showwarning("Advertencia", "El campo Stock debe ser un valor numérico entero")
                self.medicamentos.focus_force()
            else:
                self.cursor.execute(f"UPDATE medicamentos SET nombre='{nombre}', unidad='{unidad}', precio_unitario='{precio}', stock='{stock}' WHERE id_medicamento='{id}'")
                self.conexion.commit()
                self.recargar_medicamentos()
                msg.showinfo("Éxito", "Medicamentos actualizados exitosamente")
                self.recargar_medicamentos()
                self.medicamentos.focus_force()
                self.entry_id.delete(0, END)
                self.entry_nombre.delete(0, END)
                self.entry_unidad.delete(0, END)
                self.entry_precio.delete(0, END)
                self.entry_stock.delete(0, END)

    #
    # MÓDULO: RECETAS MÉDICAS
    # Asocia medicamentos a una consulta específica, indicando
    # dosis, días de tratamiento y cantidad a dispensar.
    #
    def recetasf(self): 
        if self.ventana_toplevel_abierta("recetas"):
            return
        self.recetas = Toplevel(self.root)
        self._register_toplevel('recetas', self.recetas)
        self.recetas.title("Recetas Médicas")
        self.recetas.geometry("1280x720+0+0")
        self.recetas.iconbitmap("logo_animalac.ico")
        self.recetas.config(bg="LightSkyBlue3")

        #Creación del Menú
        menubar1 = Menu(self.recetas)
        self.recetas.config(menu=menubar1)
        op1 = Menu(menubar1)
        op2 = Menu(menubar1)
        op3 = Menu(menubar1)

        menubar1.add_cascade(label="Menú", menu=op1)
        op1.add_command(label="Inicio", command=self.irinicio)

        menubar1.add_cascade(label="Gestión", menu=op2)
        op2.add_command(label="Propietarios", command=self.propietariosf)
        op2.add_command(label="Veterinarios", command=self.veterinariosf)
        op2.add_command(label="Mascotas", command=self.mascotasf)
        op2.add_command(label="Consultas", command=self.consultasf)
        op2.add_command(label="Medicamentos", command=self.medicamentosf)
        op2.add_command(label="Recetas", command=self.recetasf)

        menubar1.add_cascade(label="Sistema", menu=op3)
        op3.add_command(label="Reportes", command=self.reportesf)
        op3.add_command(label="Acerca de", command=self.acerca_def)
        op3.add_command(label="Equipo", command=self.equipof)
        op3.add_separator()
        op3.add_command(label="Salir", command=self.salir)

        #Creación de la etiqueta de bienvenida
        Label(self.recetas, text="📝 Recetas Médicas", font=("Impact", 48), fg="DodgerBlue4", bg="LightSkyBlue3").place(x=60, y=40)

        #Creación del LabelFrame para registrar/editar receta
        self.lblframe_receta = LabelFrame(self.recetas, text="📝 Registrar Receta", font=("Impact", 20),
                                          fg="DodgerBlue4", bg="light steel blue", width=1080, height=290)
        self.lblframe_receta.place(x=60, y=150)

        #Creación de Labels
        Label(self.lblframe_receta, text="🆔 ID:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=20, y=20)
        Label(self.lblframe_receta, text="📅 Consulta:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=150, y=20)
        Label(self.lblframe_receta, text="💊 Medicamento:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=500, y=20)
        Label(self.lblframe_receta, text="💉 Dosis:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=20, y=110)
        Label(self.lblframe_receta, text="🗓 Días:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=500, y=110)
        Label(self.lblframe_receta, text="🔢 Cantidad:", font=("Impact", 16, "bold"), fg="DodgerBlue4", bg="light steel blue").place(x=750, y=110)

        #Creación de Entry para ingresar datos de la receta
        self.entry_id_receta = Entry(self.lblframe_receta, font=("Comic Sans MS", 14), width=8)
        self.entry_id_receta.place(x=20, y=60)

        ids_consulta = [str(fila[0]) for fila in self.cursor.execute("SELECT id_consulta FROM consultas").fetchall()]
        self.cmbox_consulta = ttk.Combobox(self.lblframe_receta, font=("Comic Sans MS", 14), width=27, values=ids_consulta)
        self.cmbox_consulta.place(x=150, y=60)

        nom_medicamento = [str(fila[0]) for fila in self.cursor.execute("SELECT nombre FROM medicamentos").fetchall()]
        self.cmbox_medicamento = ttk.Combobox(self.lblframe_receta, font=("Comic Sans MS", 14), width=27, values=nom_medicamento)
        self.cmbox_medicamento.place(x=500, y=60)

        self.entry_dosis = Entry(self.lblframe_receta, font=("Comic Sans MS", 14), width=38)
        self.entry_dosis.place(x=20, y=150)
        self.entry_dias = Entry(self.lblframe_receta, font=("Comic Sans MS", 14), width=19)
        self.entry_dias.place(x=500, y=150)
        self.entry_cantidad = Entry(self.lblframe_receta, font=("Comic Sans MS", 14), width=25)
        self.entry_cantidad.place(x=750, y=150)

        #Creación de botones
        self.btn_guardar = Button(self.lblframe_receta, text="💾Guardar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.guardarrec)
        self.btn_guardar.place(x=160, y=195)
        self.btn_editar = Button(self.lblframe_receta, text="🔄Actualizar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.actualizarrec)
        self.btn_editar.place(x=360, y=195)
        self.btn_limpiar = Button(self.lblframe_receta, text="🧹Limpiar", font=("Impact", 16), 
                                   fg="white", bg="DodgerBlue4", width=12, command=self.limpiarrec)
        self.btn_limpiar.place(x=560, y=195)
        self.btn_eliminar = Button(self.lblframe_receta, text="🗑️Eliminar", font=("Impact", 16), 
                                   fg="white", bg="brown4", width=12, command=self.eliminarrec)
        self.btn_eliminar.place(x=760, y=195)

        #Creación del LabelFrame para mostrar el historial de recetas
        self.lblframe_historial = LabelFrame(self.recetas, text="📝 Historial de Recetas", font=("Impact", 20),
                                             fg="DodgerBlue4", bg="light steel blue", width=1080, height=230)
        self.lblframe_historial.place(x=60, y=450)

        #Creación del Treeview para mostrar el historial de recetas
        self.tree_recetas = ttk.Treeview(self.lblframe_historial,
            columns=("ID", "Consulta", "Medicamento", "Dosis", "Días", "Cantidad"),
             show="headings", height=7)
        self.tree_recetas.heading("ID", text="ID")
        self.tree_recetas.heading("Consulta", text="Consulta")
        self.tree_recetas.heading("Medicamento", text="Medicamento")
        self.tree_recetas.heading("Dosis", text="Dosis")
        self.tree_recetas.heading("Días", text="Días")
        self.tree_recetas.heading("Cantidad", text="Cantidad")
        self.tree_recetas.column("ID", width=50)
        self.tree_recetas.column("Consulta", width=230)
        self.tree_recetas.column("Medicamento", width=300)
        self.tree_recetas.column("Dosis", width=220)
        self.tree_recetas.column("Días", width=100)
        self.tree_recetas.column("Cantidad", width=150)
        self.tree_recetas.place(x=10, y=10)

        self.recargar_recetas()

        Button(self.recetas, text="🚪 Cerrar sesión", command=self.cerrars, bg="brown4", fg="white", font=("Impact", 12)).place(x=1140, y=60)

        self._cargar_logo(self.recetas, y_pos=40)  # Logo alineado con el título
        Label(self.recetas, text=f"{self.usuario_actual}", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 15)).place(x=1140, y=20)

    # Recargar el Treeview de recetas desde la BD
    def recargar_recetas(self):
        for item in self.tree_recetas.get_children():
            self.tree_recetas.delete(item)
        registros = self.cursor.execute("SELECT id_receta, id_consulta, id_medicamento, dosis, dias, cantidad FROM recetas").fetchall()
        for fila in registros:
            self.tree_recetas.insert("", "end", values=fila)
    
    # Guardar nueva receta médica en la BD
    def guardarrec(self):
        id=self.entry_id_receta.get()
        consulta=self.cmbox_consulta.get() 
        medicamento=self.cmbox_medicamento.get()
        dosis=self.entry_dosis.get()
        dias=self.entry_dias.get()
        cantidad=self.entry_cantidad.get()


        if id=="" or consulta=="" or medicamento=="" or dosis=="" or dias=="" or cantidad=="":
            msg.showwarning("Advertencia", "Debe completar todos los campos")
            self.recetas.focus_force()

        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.recetas.focus_force()

        elif not self._validar_combo(consulta, self.cmbox_consulta['values'], "Consulta"):
            self.recetas.focus_force()

        elif not self._validar_combo(medicamento, self.cmbox_medicamento['values'], "Medicamento"):
            self.recetas.focus_force()

        elif not self._es_entero(dias):
            msg.showwarning("Advertencia", "El campo Días debe ser un valor numérico entero")
            self.recetas.focus_force()

        elif not self._es_entero(cantidad):
            msg.showwarning("Advertencia", "El campo Cantidad debe ser un valor numérico entero")
            self.recetas.focus_force()

        elif self.cursor.execute(f"SELECT * FROM recetas WHERE id_receta='{id}'").fetchone():
            msg.showwarning("Advertencia", "Ya existe una receta con ese ID")
            self.recetas.focus_force()

        else:
            self.cursor.execute(f"INSERT INTO recetas (id_receta, id_consulta, id_medicamento, dosis, dias, cantidad) VALUES ('{id}', '{consulta}', '{medicamento}', '{dosis}', '{dias}', '{cantidad}')")
            self.conexion.commit()
            self.tree_recetas.insert("", "end", values=(id, consulta, medicamento, dosis, dias, cantidad))
            msg.showinfo("Éxito", "Receta registrada exitosamente")
            self.recetas.focus_force()
            self.entry_id_receta.delete(0, END)
            self.cmbox_consulta.delete(0, END)
            self.cmbox_medicamento.delete(0, END)
            self.entry_dosis.delete(0, END)
            self.entry_dias.delete(0, END)
            self.entry_cantidad.delete(0, END)
            self.recargar_recetas()

    # Limpiar campos del formulario de recetas
    def limpiarrec(self):
        self.recetas.focus_force()
        self.entry_id_receta.delete(0, END)
        self.cmbox_consulta.delete(0, END)
        self.cmbox_medicamento.delete(0, END)
        self.entry_dosis.delete(0, END)
        self.entry_dias.delete(0, END)
        self.entry_cantidad.delete(0, END)
        self.recargar_recetas()

    # Eliminar receta de la BD (con confirmación)
    def eliminarrec(self):
        id=self.entry_id_receta.get()

        if id=="":
            msg.showwarning("Advertencia", "Debe ingresar el ID de la receta a eliminar")
            self.recetas.focus_force()
        
        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.recetas.focus_force()
        
        elif not self.cursor.execute(f"SELECT * FROM recetas WHERE id_receta='{id}'").fetchone():
            msg.showwarning("Advertencia", "No existe una recetas con ese ID")
            self.recetas.focus_force()
        
        else:
            if msg.askyesno("Confirmación", "¿Está seguro que desea eliminar esta receta?"):
                self.cursor.execute(f"DELETE FROM recetas WHERE id_receta='{id}'")
                self.conexion.commit()
                msg.showinfo("Éxito", "Receta eliminada exitosamente")
                self.recetas.focus_force()
                self.entry_id_receta.delete(0, END)
                self.cmbox_consulta.delete(0, END)
                self.cmbox_medicamento.delete(0, END)
                self.entry_dosis.delete(0, END)
                self.entry_dias.delete(0, END)
                self.entry_cantidad.delete(0, END)
                self.recargar_recetas()
                
            else:
                msg.showinfo("Cancelado", "Eliminación cancelada")
                self.recetas.focus_force()

    # Actualizar datos de una receta existente
    def actualizarrec(self):
        id=self.entry_id_receta.get()

        if id=="":
            msg.showwarning("Advertencia", "Debe ingresar el ID de la receta a actualizar")
            self.recetas.focus_force()
        
        elif not self._es_entero(id):
            msg.showwarning("Advertencia", "El campo ID debe ser un valor numérico")
            self.recetas.focus_force()

        elif not self.cursor.execute(f"SELECT * FROM recetas WHERE id_receta='{id}'").fetchone():
            msg.showwarning("Advertencia", "No existe una receta con ese ID")
            self.recetas.focus_force()

        else:
            id=self.entry_id_receta.get()
            consulta=self.cmbox_consulta.get() 
            medicamento=self.cmbox_medicamento.get()
            dosis=self.entry_dosis.get()
            dias=self.entry_dias.get()
            cantidad=self.entry_cantidad.get()

            if id=="" or consulta=="" or medicamento=="" or dosis=="" or dias=="" or cantidad=="":
                msg.showwarning("Advertencia", "Debe completar todos los campos")
                self.recetas.focus_force()
            elif not self._validar_combo(consulta, self.cmbox_consulta['values'], "Consulta"):
                self.recetas.focus_force()
            elif not self._validar_combo(medicamento, self.cmbox_medicamento['values'], "Medicamento"):
                self.recetas.focus_force()
            elif not self._es_entero(dias):
                msg.showwarning("Advertencia", "El campo Días debe ser un valor numérico entero")
                self.recetas.focus_force()
            elif not self._es_entero(cantidad):
                msg.showwarning("Advertencia", "El campo Cantidad debe ser un valor numérico entero")
                self.recetas.focus_force()
            else:
                self.cursor.execute(f"UPDATE recetas SET id_consulta='{consulta}', id_medicamento='{medicamento}', dosis='{dosis}', dias='{dias}', cantidad='{cantidad}' WHERE id_receta='{id}'")
                self.conexion.commit()
                self.recargar_recetas()
                msg.showinfo("Éxito", "Receta actualizada exitosamente")
                self.recetas.focus_force()
                self.entry_id_receta.delete(0, END)
                self.cmbox_consulta.delete(0, END)
                self.cmbox_medicamento.delete(0, END)
                self.entry_dosis.delete(0, END)
                self.entry_dias.delete(0, END)
                self.entry_cantidad.delete(0, END)

    #
    # MÓDULO: REPORTES
    # Muestra estadísticas de la clínica: totales de mascotas,
    # consultas e ingresos; consultas por veterinario; stock
    # bajo; y mascotas con historial. Permite exportar a PDF.
    #
    def reportesf(self): 
        if self.ventana_toplevel_abierta("reportes"):
            return
        self.reportes = Toplevel(self.root)
        self._register_toplevel('reportes', self.reportes)
        self.reportes.title("Reportes")
        self.reportes.geometry("1280x720+0+0")
        self.reportes.iconbitmap("logo_animalac.ico")
        self.reportes.config(bg="LightSkyBlue3")

        #Creación del Menú
        menubar1 = Menu(self.reportes)
        self.reportes.config(menu=menubar1)
        op1 = Menu(menubar1)
        op2 = Menu(menubar1)
        op3 = Menu(menubar1)

        menubar1.add_cascade(label="Menú", menu=op1)
        op1.add_command(label="Inicio", command=self.irinicio)

        menubar1.add_cascade(label="Gestión", menu=op2)
        op2.add_command(label="Propietarios", command=self.propietariosf)
        op2.add_command(label="Veterinarios", command=self.veterinariosf)
        op2.add_command(label="Mascotas", command=self.mascotasf)
        op2.add_command(label="Consultas", command=self.consultasf)
        op2.add_command(label="Medicamentos", command=self.medicamentosf)
        op2.add_command(label="Recetas", command=self.recetasf)

        menubar1.add_cascade(label="Sistema", menu=op3)
        op3.add_command(label="Reportes", command=self.reportesf)
        op3.add_command(label="Acerca de", command=self.acerca_def)
        op3.add_command(label="Equipo", command=self.equipof)
        op3.add_separator()
        op3.add_command(label="Salir", command=self.salir)


        # Variables con los datos estadísticos del reporte
        mascotas=self.cursor.execute("SELECT COUNT(*) FROM mascotas").fetchone()[0]
        consultas=self.cursor.execute("SELECT COUNT(*) FROM consultas").fetchone()[0]
        stockbajo=self.cursor.execute("SELECT COUNT(*) FROM medicamentos WHERE stock<10").fetchone()[0]
        ingresos=self.cursor.execute("SELECT SUM(costo) FROM consultas").fetchone()[0]



        #Creación de la etiqueta de título
        Label(self.reportes, text="📊 Reportes", font=("Impact", 48), fg="DodgerBlue4", bg="LightSkyBlue3").place(x=60, y=30)

        #LabelFrame Total Mascotas
        self.lblframe_mascotas = LabelFrame(self.reportes, text="🐾 Total mascotas", font=("Impact", 12),
                                            fg="DodgerBlue4", bg="light steel blue", width=200, height=80)
        self.lblframe_mascotas.place(x=60, y=130)
        Label(self.lblframe_mascotas, text=f"{mascotas}", font=("Impact", 28), fg="DodgerBlue4", bg="light steel blue").place(x=10, y=5)

        #LabelFrame Consultas mes
        self.lblframe_consultas_mes = LabelFrame(self.reportes, text="📅 Consultas", font=("Impact", 12),
                                                 fg="DodgerBlue4", bg="light steel blue", width=200, height=80)
        self.lblframe_consultas_mes.place(x=280, y=130)
        Label(self.lblframe_consultas_mes, text=f"{consultas}", font=("Impact", 28), fg="DodgerBlue4", bg="light steel blue").place(x=10, y=5)

        #LabelFrame Stock Bajo
        self.lblframe_stock_bajo = LabelFrame(self.reportes, text="📉 Stock bajo", font=("Impact", 12),
                                              fg="brown4", bg="light steel blue", width=200, height=80)
        self.lblframe_stock_bajo.place(x=500, y=130)
        Label(self.lblframe_stock_bajo, text=f"{stockbajo}", font=("Impact", 28), fg="brown4", bg="light steel blue").place(x=10, y=5)

        #LabelFrame Ingresos mes
        self.lblframe_ingresos = LabelFrame(self.reportes, text="📊 Ingresos", font=("Impact", 12),
                                            fg="DodgerBlue4", bg="light steel blue", width=200, height=80)
        self.lblframe_ingresos.place(x=720, y=130)
        Label(self.lblframe_ingresos, text=f"L.{ingresos}", font=("Impact", 28), fg="DodgerBlue4", bg="light steel blue").place(x=10, y=5)

        #LabelFrame Consultas por Veterinario
        self.lblframe_por_vet = LabelFrame(self.reportes, text="🩺 Consultas por Veterinario", font=("Impact", 16),
                                           fg="DodgerBlue4", bg="light steel blue", width=520, height=220)
        self.lblframe_por_vet.place(x=60, y=240)


        #Botón PDF Consultas por Veterinario
        self.btn_pdf_vet = Button(self.reportes, text="📄PDF", font=("Impact", 12),
                      fg="white", bg="DodgerBlue4", width=8, command=self.export_vet_pdf)
        self.btn_pdf_vet.place(x=490, y=240)

        #Treeview Consultas por Veterinario
        self.tree_veterinarios = ttk.Treeview(self.lblframe_por_vet,
                                              columns=("Veterinario", "Especialidad", "Consultas", "Ingresos"),
                                              show="headings", height=6)
        self.tree_veterinarios.heading("Veterinario", text="Veterinario")
        self.tree_veterinarios.heading("Especialidad", text="Especialidad")
        self.tree_veterinarios.heading("Consultas", text="Consultas")
        self.tree_veterinarios.heading("Ingresos", text="Ingresos")
        self.tree_veterinarios.column("Veterinario", width=175)
        self.tree_veterinarios.column("Especialidad", width=130)
        self.tree_veterinarios.column("Consultas", width=90)
        self.tree_veterinarios.column("Ingresos", width=100)
        self.tree_veterinarios.place(x=10, y=20)

        # Poblar Treeview Consultas por Veterinario
        try:
            qry = ("SELECT v.nombre, v.especialidad, COUNT(c.id_consulta) AS consultas, COALESCE(SUM(c.costo),0) AS ingresos "
                   "FROM veterinarios v LEFT JOIN consultas c ON v.id_veterinario = c.id_veterinario "
                   "GROUP BY v.id_veterinario ORDER BY consultas DESC")
            for fila in self.cursor.execute(qry).fetchall():
                # formatear ingresos como moneda local simple
                ingresos = f"L.{fila[3]:.2f}" if fila[3] is not None else "L.0.00"
                self.tree_veterinarios.insert("", "end", values=(fila[0], fila[1], fila[2], ingresos))
        except Exception:
            pass


        #LabelFrame Stock Bajo (<10 uds.)
        self.lblframe_stock = LabelFrame(self.reportes, text="⚠️ Stock Bajo (<10 uds.)", font=("Impact", 16),
                                         fg="DodgerBlue4", bg="light steel blue", width=520, height=220)
        self.lblframe_stock.place(x=620, y=240)

        #Botón PDF Stock Bajo
        self.btn_pdf_stock = Button(self.reportes, text="📄PDF", font=("Impact", 12),
                        fg="white", bg="DodgerBlue4", width=8, command=self.export_stock_pdf)
        self.btn_pdf_stock.place(x=1050, y=240)

        #Treeview Stock Bajo
        self.tree_stock = ttk.Treeview(self.lblframe_stock,
                                       columns=("Medicamento", "Stock", "Estado"),
                                       show="headings", height=6)
        self.tree_stock.heading("Medicamento", text="Medicamento")
        self.tree_stock.heading("Stock", text="Stock")
        self.tree_stock.heading("Estado", text="Estado")
        self.tree_stock.column("Medicamento", width=250)
        self.tree_stock.column("Stock", width=100)
        self.tree_stock.column("Estado", width=145)
        self.tree_stock.place(x=10, y=20)

        # Poblar Treeview Stock Bajo
        try:
            registros = self.cursor.execute("SELECT nombre, stock FROM medicamentos WHERE stock < 10 ORDER BY stock ASC").fetchall()
            for nombre, stock in registros:
                if stock <= 0:
                    estado = "Agotado"
                elif stock < 5:
                    estado = "Crítico"
                else:
                    estado = "Bajo"
                self.tree_stock.insert("", "end", values=(nombre, stock, estado))
        except Exception:
            pass

        #LabelFrame Mascotas con Historial de Consultas
        self.lblframe_mascotas_hist = LabelFrame(self.reportes, text="🐾 Mascotas con Historial de Consultas", font=("Impact", 16),
                                                 fg="DodgerBlue4", bg="light steel blue", width=1080, height=200)
        self.lblframe_mascotas_hist.place(x=60, y=480)

        #Botón PDF Mascotas
        self.btn_pdf_mascotas = Button(self.reportes, text="📄PDF", font=("Impact", 12),
                           fg="white", bg="DodgerBlue4", width=8, command=self.export_mascotas_pdf)
        self.btn_pdf_mascotas.place(x=1050, y=480)

        #Treeview Mascotas con Historial (mostrar solo mascotas con >1 consulta)
        self.tree_mascotas = ttk.Treeview(self.lblframe_mascotas_hist,
                                          columns=("Mascota", "Especie", "Total consultas", "Propietario"),
                                          show="headings", height=5)
        self.tree_mascotas.heading("Mascota", text="Mascota")
        self.tree_mascotas.heading("Especie", text="Especie")
        self.tree_mascotas.heading("Total consultas", text="Total consultas")
        self.tree_mascotas.heading("Propietario", text="Propietario")
        self.tree_mascotas.column("Mascota", width=300)
        self.tree_mascotas.column("Especie", width=180)
        self.tree_mascotas.column("Total consultas", width=150)
        self.tree_mascotas.column("Propietario", width=350)
        self.tree_mascotas.place(x=10, y=20)

        # Poblar Treeview Mascotas con historial (>1 consulta)
        try:
            qry = ("SELECT m.nombre, m.especie, COUNT(c.id_consulta) AS total, p.nombre "
                   "FROM mascotas m JOIN consultas c ON m.id_mascota = c.id_mascota "
                   "JOIN propietarios p ON m.id_propietario = p.id_propietario "
                   "GROUP BY m.id_mascota HAVING COUNT(c.id_consulta) > 1 ORDER BY total DESC")
            for nombre, especie, total, propietario in self.cursor.execute(qry).fetchall():
                self.tree_mascotas.insert("", "end", values=(nombre, especie, total, propietario))
        except Exception:
            pass

        Button(self.reportes, text="🚪 Cerrar sesión", command=self.cerrars, bg="brown4", fg="white", font=("Impact", 12)).place(x=1140, y=60)

        self._cargar_logo(self.reportes, y_pos=30)  # Logo alineado con el título
        Label(self.reportes, text=f"{self.usuario_actual}", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 15)).place(x=1140, y=20)
        Label(self.reportes, text=f"{self.usuario_actual}", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 15)).place(x=1140, y=20)

    # Función genérica de exportación a PDF
    # Recibe cualquier Treeview y genera un archivo PDF con sus
    # datos usando la librería ReportLab. Si no está instalada,
    # muestra instrucciones de instalación al usuario.
    def _export_tree_to_pdf(self, tree, title="Reporte"):
        try:
            from reportlab.lib.pagesizes import letter, landscape
            from reportlab.pdfgen import canvas
        except Exception:
            msg.showwarning("Dependencia", "Instale 'reportlab' (pip install reportlab en su CMD) para exportar PDFs.")
            self.reportes.focus_force()
            return

        file_path = filedialog.asksaveasfilename(defaultextension='.pdf', filetypes=[('PDF', '*.pdf')], initialfile=title.replace(' ', '_') + '.pdf')
        if not file_path:
            return

        c = canvas.Canvas(file_path, pagesize=landscape(letter))
        width, height = landscape(letter)
        c.setFont('Helvetica-Bold', 16)
        c.drawString(40, height - 40, title)
        c.setFont('Helvetica', 10)
        y = height - 70
        cols = list(tree['columns'])
        col_count = len(cols) if cols else 1
        col_width = (width - 80) / col_count

        # header
        for i, col in enumerate(cols):
            header = tree.heading(col).get('text', col)
            c.drawString(40 + i * col_width, y, str(header))
        y -= 18

        for iid in tree.get_children():
            vals = tree.item(iid).get('values', [])
            for i, v in enumerate(vals):
                c.drawString(40 + i * col_width, y, str(v))
            y -= 16
            if y < 40:
                c.showPage()
                c.setFont('Helvetica', 10)
                y = height - 40

        c.save()
        msg.showinfo('Exportado', f'PDF guardado en: {file_path}')
        self.reportes.focus_force()

    # Exportar reporte de consultas por veterinario a PDF
    def export_vet_pdf(self):
        self._export_tree_to_pdf(self.tree_veterinarios, 'Consultas por Veterinario')

    # Exportar reporte de stock bajo a PDF
    def export_stock_pdf(self):
        self._export_tree_to_pdf(self.tree_stock, 'Stock Bajo')

    # Exportar reporte de mascotas con historial a PDF
    def export_mascotas_pdf(self):
        self._export_tree_to_pdf(self.tree_mascotas, 'Mascotas con Historial')

    #
    # MÓDULO: ACERCA DE
    # Muestra información institucional de la clínica:
    # misión, visión, valores y servicios ofrecidos.
    #
    def acerca_def(self): 
        if self.ventana_toplevel_abierta("acerca_de"):
            return
        self.acerca_de = Toplevel(self.root)
        self._register_toplevel('acerca_de', self.acerca_de)
        self.acerca_de.title("Acerca de")
        self.acerca_de.geometry("1280x720+0+0")
        self.acerca_de.iconbitmap("logo_animalac.ico")
        self.acerca_de.config(bg="LightSkyBlue3")

        #Creación del Menú
        menubar1 = Menu(self.acerca_de)
        self.acerca_de.config(menu=menubar1)
        op1 = Menu(menubar1)
        op2 = Menu(menubar1)
        op3 = Menu(menubar1)

        menubar1.add_cascade(label="Menú", menu=op1)
        op1.add_command(label="Inicio", command=self.irinicio)

        menubar1.add_cascade(label="Gestión", menu=op2)
        op2.add_command(label="Propietarios", command=self.propietariosf)
        op2.add_command(label="Veterinarios", command=self.veterinariosf)
        op2.add_command(label="Mascotas", command=self.mascotasf)
        op2.add_command(label="Consultas", command=self.consultasf)
        op2.add_command(label="Medicamentos", command=self.medicamentosf)
        op2.add_command(label="Recetas", command=self.recetasf)

        menubar1.add_cascade(label="Sistema", menu=op3)
        op3.add_command(label="Reportes", command=self.reportesf)
        op3.add_command(label="Acerca de", command=self.acerca_def)
        op3.add_command(label="Equipo", command=self.equipof)
        op3.add_separator()
        op3.add_command(label="Salir", command=self.salir)

        #Creación de la etiqueta de título
        Label(self.acerca_de, text="🏥 Acerca de la Empresa", font=("Impact", 48),
              fg="DodgerBlue4", bg="LightSkyBlue3").place(x=60, y=30)

        #Creación del LabelFrame de la clínica
        self.lblframe_clinica = LabelFrame(self.acerca_de, text="", font=("Impact", 14),
                                           fg="DodgerBlue4", bg="light steel blue", width=1080, height=130)
        self.lblframe_clinica.place(x=60, y=140)

        Label(self.lblframe_clinica, text="Clínica Veterinaria ANIMALAC", font=("Impact", 22),
              fg="DodgerBlue4", bg="light steel blue").place(x=20, y=10)
        Label(self.lblframe_clinica, text="Fundada en 2026 · Comayagua, Honduras", font=("Comic Sans MS", 12),
              fg="DodgerBlue4", bg="light steel blue").place(x=20, y=45)
        Label(self.lblframe_clinica,
              text="Somos una clínica veterinaria comprometida con el bienestar animal, ofreciendo atención médica de calidad para mascotas de todas las especies.",
              font=("Comic Sans MS", 12), fg="DodgerBlue4", bg="light steel blue", justify=LEFT).place(x=20, y=75)

        #Tarjeta de Misión, Visión, Valores y Servicios
        self.lblframe_mision = LabelFrame(self.acerca_de, text="🎯 Misión", font=("Impact", 18),
                                          fg="DodgerBlue4", bg="light steel blue", width=520, height=170)
        self.lblframe_mision.place(x=60, y=290)

        Label(self.lblframe_mision,
              text="Brindar atención veterinaria integral, con calidez humana y \ntecnología actualizada, dedicados a la salud de cada mascota.",
              font=("Comic Sans MS", 13), fg="DodgerBlue4", bg="light steel blue", justify=LEFT).place(x=15, y=5)

        self.lblframe_vision = LabelFrame(self.acerca_de, text="🔭 Visión", font=("Impact", 18),
                                          fg="DodgerBlue4", bg="light steel blue", width=520, height=170)
        self.lblframe_vision.place(x=620, y=290)

        Label(self.lblframe_vision,
              text="Ser la clínica veterinaria de referencia en Honduras, \nreconocida por excelencia, innovación y compromiso con la \nvida animal.",
              font=("Comic Sans MS", 13), fg="DodgerBlue4", bg="light steel blue", justify=LEFT).place(x=15, y=5)

        self.lblframe_valores = LabelFrame(self.acerca_de, text="💎 Valores", font=("Impact", 18),
                                           fg="DodgerBlue4", bg="light steel blue", width=520, height=170)
        self.lblframe_valores.place(x=60, y=490)

        Label(self.lblframe_valores,
              text="Compromiso · Responsabilidad · Empatía · Profesionalismo \n· Ética · Amor por los animales",
              font=("Comic Sans MS", 13), fg="DodgerBlue4", bg="light steel blue", justify=LEFT).place(x=15, y=5)

        self.lblframe_servicios = LabelFrame(self.acerca_de, text="🩺 Servicios", font=("Impact", 18),
                                             fg="DodgerBlue4", bg="light steel blue", width=520, height=170)
        self.lblframe_servicios.place(x=620, y=490)

        Label(self.lblframe_servicios,
              text="Consultas generales · Cirugía · Vacunación · Desparasitación · \nDermatología · Laboratorio · Farmacia",
              font=("Comic Sans MS", 13), fg="DodgerBlue4", bg="light steel blue", justify=LEFT).place(x=15, y=5)

        Button(self.acerca_de, text="🚪 Cerrar sesión", command=self.cerrars, bg="brown4", fg="white", font=("Impact", 12)).place(x=1140, y=60)

        self._cargar_logo(self.acerca_de, y_pos=30)  # Logo alineado con el título
    # Abrir la página del equipo de desarrollo en el navegador
    def equipof(self): 
        webbrowser.open("https://alejandropadilla780.github.io/Equipo-ANIMALAC/")

    # Cerrar sesión: destruye todos los Toplevel y regresa al Login
    def cerrars(self):
        # 1. Obtenemos todos los elementos que dependen de self.root
        for widget in self.root.winfo_children():
        # 2. Si el widget es un Toplevel, lo destruimos
            if isinstance(widget, Toplevel):
                widget.destroy()

        # 3. Aseguramos que la ventana principal (Login) esté visible y tenga el foco
        self.root.deiconify() # Por si estaba oculta con withdraw()
        self.root.focus_force() # Fuerza el foco al login
        print("Sesión cerrada correctamente.")

    # Salir desde el menú: cierra todo el programa con mensaje de confirmación
    def salir(self, ventana=None):
        if msg.askokcancel("Salir", "¿Está seguro que desea salir del programa?"):
            self.root.destroy()

    #
    # MÓDULO: GESTIÓN DE USUARIOS
    # Permite crear nuevas cuentas de acceso al sistema.
    #
    def crear_usuario(self):
        if self.ventana_toplevel_abierta("crear_user"):
            return
        self.crear_user = Toplevel(self.root, bg="LightSkyBlue3")
        self._register_toplevel('crear_user', self.crear_user)
        self.crear_user.title("Crear Usuario")
        self.crear_user.geometry("500x300+400+200")
        self.crear_user.iconbitmap("logo_animalac.ico")
        self.crear_user.focus_set()

        self.user=StringVar()
        self.pw=StringVar()
        self._pw_visible_crearuser = False

        # Título del formulario de registro de usuario
        Label(self.crear_user, text="🔐 Crear Cuenta de Acceso", bg="LightSkyBlue3",
              fg="DodgerBlue4", font=("Impact", 16)).place(x=60, y=20)

        # Aquí se implementaría la lógica para crear un nuevo usuario en la base de datos
        Label(self.crear_user, text="👤 Nombre de Usuario", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 14)).place(x=20, y=100)
        self.nombre= Entry(self.crear_user, width=30, textvariable=self.user)
        self.nombre.place(x=200, y=100)
        Label(self.crear_user, text="🔑 Contraseña", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 14)).place(x=20, y=130)
        self.contraseña= Entry(self.crear_user, width=30, show="*", textvariable=self.pw)
        self.contraseña.place(x=200, y=130)

        Button(self.crear_user, text=" 👁 ", font=("Arial", 10), bg="LightSkyBlue3", fg="DodgerBlue4", cursor="hand2", command=self.ojo2).place(x=410, y=130)

        Button(self.crear_user, text="✅ Crear Usuario", bg="LightSkyBlue3", fg="DodgerBlue4", font=("Impact", 14), command=self.registrar_usuario).place(x=150, y=200)
    
    # Insertar el nuevo usuario en la BD con validaciones
    # Verifica: campos no vacíos, nombre único, mínimo 6 chars.
    def registrar_usuario(self):
        if self.user.get() == "" or self.pw.get() == "":
            msg.showwarning("Advertencia", "Debe completar ambos campos para crear un usuario.")
            self.crear_user.focus_set()
            return
        else: 
                self.cursor.execute(f"SELECT * FROM usuarios WHERE nombre='{self.user.get()}'")
                if self.cursor.fetchone():
                    msg.showwarning("Advertencia", "El nombre de usuario ya existe. Por favor, elija otro.")
                    self.crear_user.focus_set()
                    return
                
                elif len(self.pw.get()) < 6:
                    msg.showwarning("Advertencia", "La contraseña debe tener al menos 6 caracteres.")
                    self.crear_user.focus_set()
                    return
                else:
                    self.cursor.execute(f"INSERT INTO usuarios (nombre, contraseña) VALUES ('{self.user.get()}', '{self.pw.get()}')")
                    self.conexion.commit()
                    msg.showinfo("Registro", f"Usuario '{self.user.get()}' registrado correctamente.")
                    self.crear_user.destroy()

    # Utilidades de validación de tipos de datos

    def _es_entero(self, valor):
        """Verifica si el valor proporcionado puede convertirse a entero."""
        try:
            int(str(valor).strip())
            return True
        except Exception:
            return False

    def _es_real(self, valor):
        """Verifica si el valor proporcionado puede convertirse a número decimal."""
        try:
            float(str(valor).strip())
            return True
        except Exception:
            return False

    def _validar_combo(self, valor, valores_validos, etiqueta):
        """Verifica que el valor seleccionado en un Combobox sea válido.
        Muestra advertencia si no está en la lista de opciones permitidas."""
        if str(valor).strip() not in [str(v) for v in valores_validos]:
            msg.showwarning("Advertencia", f"Debe utilizar un valor válido en {etiqueta}")
            return False
        return True

    # Abrir página de soporte técnico en el navegador
    def mostrar_ayuda(self):
        webbrowser.open("https://alejandropadilla780.github.io/Soporte-T-cnico-ANIMALAC/")

    # Toggle para mostrar/ocultar contraseña en el Login
    def ojo(self):
        if self._pw_visible:
            self.pw_entry.config(show="*")
            self._pw_visible = False
        else:
            self.pw_entry.config(show="")
            self._pw_visible = True

    # Toggle para mostrar/ocultar contraseña en Crear Usuario
    def ojo2(self):
        if self._pw_visible_crearuser:
            self.contraseña.config(show="*")
            self._pw_visible_crearuser = False
        else:
            self.contraseña.config(show="")
            self._pw_visible_crearuser = True


        self.destroy()
        self.iniciar_sesion()
    # Navegar al Inicio: cierra módulos abiertos y enfoca el dashboard
    def irinicio(self):
        # Cierra otras ventanas Toplevel abiertas y muestra/trae la ventana 'inicio'
        if hasattr(self, '_toplevels'):
            for name, win in list(self._toplevels.items()):
                if name != 'inicio':
                    try:
                        if win and win.winfo_exists():
                            win.destroy()
                    except Exception:
                        pass
                    try:
                        del self._toplevels[name]
                    except Exception:
                        pass

        # Intentar traer la ventana 'inicio' al frente
        inicio = None
        if hasattr(self, '_toplevels') and 'inicio' in self._toplevels:
            inicio = self._toplevels.get('inicio')
        else:
            inicio = getattr(self, 'inicio', None)

        if inicio:
            try:
                inicio.deiconify()
                inicio.lift()
                inicio.focus_force()
            except Exception:
                pass

    #
    # CONEXIÓN Y CREACIÓN DE LA BASE DE DATOS
    # Crea el archivo SQLite si no existe, y dentro de él las
    # 7 tablas del sistema con sus relaciones (claves foráneas).
    #
    def conectarBD(self):
        # Abre (o crea) el archivo de base de datos SQLite
        self.conexion=sqlite3.connect("clinica_veterinaria.db")
        
        # Cursor para ejecutar consultas SQL
        self.cursor=self.conexion.cursor()
    
        try:
            
          # Tabla 1: Propietarios — almacena los dueños de las mascotas
            self.conexion.execute("""
    
    CREATE TABLE IF NOT EXISTS propietarios (
        id_propietario INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre         TEXT    NOT NULL,
        telefono       TEXT    NOT NULL,
        direccion      TEXT
    )
""")

# Tabla 2: Veterinarios — médicos que atienden en la clínica
            self.conexion.execute("""
    CREATE TABLE IF NOT EXISTS veterinarios (
        id_veterinario INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre         TEXT    NOT NULL,
        especialidad   TEXT    NOT NULL,
        telefono       TEXT
    )
""")

# Tabla 3: Mascotas — pacientes de la clínica (FK  propietarios)
            self.conexion.execute("""
    CREATE TABLE IF NOT EXISTS mascotas (
        id_mascota     INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre         TEXT    NOT NULL,
        especie        TEXT    NOT NULL,
        raza           TEXT,
        edad           INTEGER,
        peso           REAL,
        id_propietario INTEGER NOT NULL,
        FOREIGN KEY (id_propietario) REFERENCES propietarios(id_propietario)
    )
""")

# Tabla 4: Consultas médicas — visitas registradas (FK  mascotas, veterinarios)
            self.conexion.execute("""
    CREATE TABLE IF NOT EXISTS consultas (
        id_consulta    INTEGER PRIMARY KEY AUTOINCREMENT,
        fecha          TEXT    NOT NULL,
        motivo         TEXT    NOT NULL,
        diagnostico    TEXT,
        costo          REAL    NOT NULL DEFAULT 0.0,
        id_mascota     INTEGER NOT NULL,
        id_veterinario INTEGER NOT NULL,
        FOREIGN KEY (id_mascota)     REFERENCES mascotas(id_mascota),
        FOREIGN KEY (id_veterinario) REFERENCES veterinarios(id_veterinario)
    )
""")

# Tabla 5: Medicamentos — inventario de productos de la farmacia
            self.conexion.execute("""
    CREATE TABLE IF NOT EXISTS medicamentos (
        id_medicamento  INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre          TEXT    NOT NULL,
        unidad          TEXT    NOT NULL,
        precio_unitario REAL    NOT NULL DEFAULT 0.0,
        stock           INTEGER NOT NULL DEFAULT 0
    )
""")

# Tabla 6: Recetas — medicamentos recetados en cada consulta (FK  consultas, medicamentos)
            self.conexion.execute("""
    CREATE TABLE IF NOT EXISTS recetas (
        id_receta      INTEGER PRIMARY KEY AUTOINCREMENT,
        id_consulta    INTEGER NOT NULL,
        id_medicamento INTEGER NOT NULL,
        dosis          TEXT    NOT NULL,
        dias           INTEGER NOT NULL,
        cantidad       INTEGER NOT NULL,
        FOREIGN KEY (id_consulta)    REFERENCES consultas(id_consulta),
        FOREIGN KEY (id_medicamento) REFERENCES medicamentos(id_medicamento)
    )
""")
# Tabla 7: Usuarios — cuentas de acceso al sistema (login)
            self.conexion.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre     TEXT    NOT NULL,
        contraseña   TEXT    NOT NULL)
""")

# Confirmar la creación de todas las tablas en la BD
            self.conexion.commit()
        except sqlite3.OperationalError:
            pass   # Las tablas ya existen; no se hace nada


    # Método para colocar el logo en una ventana dada
    # x_pos e y_pos permiten alinearlo con el título principal de cada página
    def _cargar_logo(self, ventana, x_pos=60, y_pos=25):
        try:
            ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logo_animalac.ico")
            img = Image.open(ruta).resize((80, 80), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            lbl = Label(ventana, image=photo, bg="LightSkyBlue3")
            lbl.image = photo  # Mantener referencia para que no sea eliminado por el garbage collector
            lbl.place(x=x_pos, y=y_pos)
        except Exception:
            pass  # Si el archivo no se encuentra, simplemente no se muestra el logo


# Punto de entrada: instanciar la aplicación y arrancar
aplicacion1 = Aplicacion()