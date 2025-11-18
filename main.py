import kivy
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.lang import Builder
from functools import partial
from kivy.clock import Clock
from kivy.uix.image import AsyncImage
from kivy.properties import ObjectProperty
from kivy.uix.behaviors.button import ButtonBehavior  # <-- ¡IMPORTANTE!

from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, Line

import database as db
import json

Window.clearcolor = (0.1, 0.1, 0.1, 1)


class MainScreen(Screen):
    """
    Pantalla principal que muestra la lista de juegos y los filtros.
    """
    current_status_filter = 'Todos'

    def on_enter(self, *args):
        Clock.schedule_once(self.buscar_juegos, 0)

    def filtrar_por_status(self, status, *args):
        self.current_status_filter = status
        self.buscar_juegos()

    def buscar_juegos(self, *args):
        self.ids.lista_juegos.clear_widgets()
        title = self.ids.search_title.text
        platform = self.ids.search_platform.text
        status = self.current_status_filter

        juegos = db.read_juegos_filtrados(title, platform, status)

        if not juegos:
            self.ids.lista_juegos.add_widget(
                Label(text="No se encontraron juegos con esos filtros.",
                      font_size='18sp',
                      color=[0.8, 0.8, 0.8, 1])
            )

        for juego in juegos:
            self.ids.lista_juegos.add_widget(
                JuegoListItem(juego_info=juego, app_root=self)
            )

    def ir_a_detalles(self, juego_info, *args):
        detail_screen = self.manager.get_screen('details')
        detail_screen.cargar_juego(juego_info)
        self.manager.current = 'details'


class DetailScreen(Screen):
    """
    Pantalla que muestra toda la información de un solo juego.
    """
    juego_info = ObjectProperty(None)

    def cargar_juego(self, juego_info):
        self.juego_info = juego_info

        self.ids.detail_image.source = juego_info['imageUrl'] or ''
        self.ids.detail_title.text = juego_info['title']
        self.ids.detail_platform.text = f"Plataforma: {juego_info['platform'] or 'N/A'}"
        self.ids.detail_status.text = f"Estado: {juego_info['status'] or 'N/A'}"

        # --- ¡CAMBIO! Cargamos los nuevos campos fijos ---
        self.ids.detail_personajes.text = f"[b]Personajes Favoritos:[/b]\n{juego_info.get('personajes_favoritos') or 'N/A'}"
        self.ids.detail_horas.text = f"[b]Horas Jugadas:[/b]\n{juego_info.get('horas_jugadas') or 'N/A'}"
        # -------------------------------------------------

    def ir_a_editar(self):
        if not self.juego_info: return
        editor_screen = self.manager.get_screen('editor')
        editor_screen.preparar_para_editar(self.juego_info)
        self.manager.current = 'editor'

    def borrar_juego(self):
        if self.juego_info:
            db.delete_juego(self.juego_info['id'])
            self.manager.current = 'main'


class EditorScreen(Screen):
    """
    Pantalla para crear un juego nuevo o editar uno existente.
    """

    # --- ¡ELIMINADO! Ya no necesitamos esta función ---
    # def add_new_field_input(self, key="", value=""):
    #     ...
    # ------------------------------------------------

    def preparar_para_crear(self):
        self.current_game_id = None
        self.ids.editor_title.text = "Añadir Nuevo Juego"
        self.ids.title_input.text = ""
        self.ids.platform_input.text = ""
        self.ids.status_input.text = "Pendiente"
        self.ids.imageUrl_input.text = ""
        self.ids.message_label.text = ""

        # --- ¡CAMBIO! Limpiamos los nuevos campos fijos ---
        self.ids.horas_input.text = ""
        self.ids.personajes_input.text = ""
        # ---------------------------------------------

    def preparar_para_editar(self, juego_info):
        self.current_game_id = juego_info['id']
        self.ids.editor_title.text = "Editar Juego"
        self.ids.title_input.text = juego_info['title']
        self.ids.platform_input.text = juego_info['platform']
        self.ids.status_input.text = juego_info['status'] or "Pendiente"
        self.ids.imageUrl_input.text = juego_info['imageUrl'] or ""
        self.ids.message_label.text = ""

        # --- ¡CAMBIO! Cargamos los nuevos campos fijos ---
        self.ids.horas_input.text = juego_info.get('horas_jugadas') or ""
        self.ids.personajes_input.text = juego_info.get('personajes_favoritos') or ""
        # --------------------------------------------

    def guardar_juego(self):
        title = self.ids.title_input.text
        platform = self.ids.platform_input.text
        status = self.ids.status_input.text
        imageUrl = self.ids.imageUrl_input.text

        # --- ¡CAMBIO! Leemos los nuevos campos fijos ---
        horas_jugadas = self.ids.horas_input.text.strip()
        personajes_favoritos = self.ids.personajes_input.text.strip()
        # ------------------------------------------

        if not title:
            self.ids.message_label.text = "Error: El título es obligatorio."
            return

        # --- ¡ELIMINADO! No más campos dinámicos ---
        # custom_data_dict = {}
        # ---------------------------------------

        if self.current_game_id is None:
            # --- ¡CAMBIO! Pasamos los nuevos campos ---
            db.create_juego(title, platform, status, imageUrl, horas_jugadas, personajes_favoritos)
        else:
            # --- ¡CAMBIO! Pasamos los nuevos campos ---
            db.update_juego(self.current_game_id, title, platform, status, imageUrl, horas_jugadas,
                            personajes_favoritos)

        self.manager.current = 'main'


# --- ¡WIDGET DE LISTA SIMPLIFICADO Y MÁS GRANDE! ---
class JuegoListItem(ButtonBehavior, BoxLayout):
    """
    Widget personalizado para cada fila.
    Muestra solo Imagen, Título y Estado.
    """

    def __init__(self, juego_info, app_root, **kwargs):
        super().__init__(**kwargs)

        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.height = 120  # Altura de fila aumentada
        self.spacing = 10
        self.background_color = [0.15, 0.15, 0.15, 1]

        self.juego_info = juego_info
        self.app_root = app_root
        self.bind(on_press=partial(app_root.ir_a_detalles, juego_info))

        with self.canvas.before:
            Color(rgba=self.background_color)
            self.rect = Rectangle(pos=self.pos, size=self.size)
        with self.canvas.after:
            Color(rgba=[0.3, 0.3, 0.3, 1])
            self.line = Line(width=1, rectangle=(self.x, self.y, self.width, self.height))

        self.bind(pos=self.update_canvas, size=self.update_canvas)

        # --- Contenido interno (Imagen aumentada) ---
        image = AsyncImage(
            source=juego_info['imageUrl'],
            size_hint_x=None,
            width='120dp',  # Ancho de imagen aumentado
            allow_stretch=True,
            keep_ratio=True
        )

        # --- Contenido interno (Texto) ---
        text_layout = BoxLayout(orientation='vertical', padding=[5, 10])

        title_label = Label(
            text=juego_info['title'],
            font_size='18sp',
            halign='left',
            valign='top',
            color=[1, 1, 1, 1]
        )
        title_label.bind(size=title_label.setter('text_size'))

        # --- ¡CAMBIO! Solo mostramos el estado ---
        status_label = Label(
            text=f"Estado: {juego_info['status']}",
            halign='left',
            valign='top',
            color=[0.8, 0.8, 0.8, 1]
        )
        status_label.bind(size=status_label.setter('text_size'))
        # ----------------------------------------

        text_layout.add_widget(title_label)
        text_layout.add_widget(status_label)

        # --- ¡ELIMINADO! Toda la lógica de campos personalizados ---

        self.add_widget(image)
        self.add_widget(text_layout)

    def update_canvas(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size
        self.line.rectangle = (instance.x, instance.y, instance.width, instance.height)

    def on_state(self, instance, value):
        if value == 'down':
            self.background_color = [0.3, 0.3, 0.3, 1]
        else:
            self.background_color = [0.15, 0.15, 0.15, 1]

        self.canvas.before.clear()
        with self.canvas.before:
            Color(rgba=self.background_color)
            self.rect = Rectangle(pos=self.pos, size=self.size)


class JuegosApp(App):
    def build(self):
        return Builder.load_file('juegosapp.kv')


if __name__ == '__main__':
    JuegosApp().run()