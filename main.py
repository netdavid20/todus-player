import json, os, requests
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.video import Video
from kivy.clock import Clock

SAVE = "progreso.json"

class Player(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", **kw)
        self.links = []
        self.idx = 0
        self.video = Video(options={'allow_stretch': True})
        self.txt = TextInput(hint_text="Pega aqui el link del .txt o los enlaces, uno por linea", size_hint_y=0.25, multiline=True)
        self.info = Label(text="Pega tu txt y dale CARGAR", size_hint_y=0.1)
        self.btn = Button(text="CARGAR Y REPRODUCIR", size_hint_y=0.12)
        self.btn.bind(on_press=self.cargar)
        self.add_widget(self.txt)
        self.add_widget(self.btn)
        self.add_widget(self.info)
        self.add_widget(self.video)
        self.video.bind(eos=self.siguiente)
        Clock.schedule_interval(self.guardar, 3)
        self.restaurar()

    def cargar(self, *a):
        texto = self.txt.text.strip()
        if not texto:
            return
        links = []
        # Si es un link a .txt, lo descarga
        if texto.startswith("http") and "\n" not in texto and texto.endswith(".txt"):
            try:
                r = requests.get(texto, timeout=20)
                texto = r.text
            except:
                self.info.text = "No se pudo bajar el txt, revisa internet"
                return
        for linea in texto.splitlines():
            linea = linea.strip()
            if linea.startswith("http"):
                links.append(linea)
        if not links:
            self.info.text = "No encontre enlaces en ese txt"
            return
        self.links = links
        # Si ya habia progreso del mismo txt, sigue ahi
        prog = self.leer_progreso()
        if prog and prog.get("links") == links:
            self.idx = prog.get("idx", 0)
            pos = prog.get("pos", 0)
        else:
            self.idx = 0
            pos = 0
        self.reproducir(pos)

    def reproducir(self, pos=0):
        if self.idx >= len(self.links):
            self.info.text = "Termino todo el video"
            return
        self.info.text = f"Parte {self.idx+1} de {len(self.links)}"
        self.video.source = self.links[self.idx]
        self.video.state = "play"
        # Esperar a que cargue para saltar a la posicion guardada
        def saltar(dt):
            if pos > 2:
                try:
                    self.video.seek(pos)
                except:
                    pass
        Clock.schedule_once(saltar, 1.5)

    def siguiente(self, *a):
        # Cuando termina una parte, pasa a la siguiente sola
        self.idx += 1
        self.guardar()
        if self.idx < len(self.links):
            self.reproducir(0)
        else:
            self.info.text = "Termino todo el video"

    def guardar(self, *a):
        if not self.links:
            return
        try:
            pos = self.video.position
        except:
            pos = 0
        data = {"links": self.links, "idx": self.idx, "pos": pos}
        try:
            open(SAVE, "w").write(json.dumps(data))
        except:
            pass

    def leer_progreso(self):
        try:
            if os.path.exists(SAVE):
                return json.loads(open(SAVE).read())
        except:
            pass
        return None

    def restaurar(self):
        prog = self.leer_progreso()
        if prog and prog.get("links"):
            self.links = prog["links"]
            self.idx = prog.get("idx", 0)
            self.txt.text = "\n".join(self.links)
            self.info.text = f"Te quedaste en parte {self.idx+1}. Dale CARGAR para seguir ahi."

class TodusApp(App):
    def build(self):
        return Player()

if __name__ == "__main__":
    TodusApp().run()
