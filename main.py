from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from database import buscar_departamento


class PuntoControlApp(App):
    def build(self):
        self.title = "Punto Control"
        layout = BoxLayout(orientation='vertical', padding=30, spacing=20)
        titulo = Label(text="PUNTO CONTROL", font_size=32, bold=True, color=(0, 0, 0, 1))
        self.busqueda = TextInput(
            hint_text="Departamento, Nombre, Placa o Telefono", 
            multiline=False
        )
        boton_buscar = Button(
            text="Buscar",
            font_size=22
        )
        boton_buscar.bind(on_press=self.buscar
        )
        self.resultado=Label(text="Escribe un dato para comenzar^")
        layout.add_widget(titulo)
        layout.add_widget(self.busqueda)
        layout.add_widget(boton_buscar)
        layout.add_widget(self.resultado)
        return layout

    def buscar(self, instance):
        numero = self.busqueda.text.strip()
        resultado=buscar_departamento(numero)
        if resultado:
            numero, torre, estado, observaciones = resultado

            self.resultado.text = (
                 f"Departamento: {numero}\n"
                 f"Torre: {torre}\n"
                 f"Estado: {estado}\n"
                 f"Observaciones: {observaciones}"
            )
        else:
            self.resultado.text = "Departamento no encontrado"

PuntoControlApp().run()