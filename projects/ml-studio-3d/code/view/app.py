"""
MLStudioApp
-----------
Point d'entrée Panda3D. Cette classe (couche VIEW) :
  - initialise la fenêtre 3D et l'éclairage,
  - construit un décor 3D d'arrière-plan discret, assorti à la palette,
  - instancie le Controller (pont vers le Model),
  - construit et affiche les 6 écrans (Accueil, Upload, Dashboard,
    Prétraitement, Entraînement, Résultats).
"""

from direct.showbase.ShowBase import ShowBase
from direct.task import Task
from panda3d.core import WindowProperties, AmbientLight, DirectionalLight, Vec4, TransparencyAttrib

from controller.app_controller import AppController
from view import theme
from view.background import make_wireframe_cube, make_floating_particles
from view.indicator3d import Indicator3D
from view.panels import (
    HomePanel,
    UploadPanel,
    DashboardPanel,
    PreprocessingPanel,
    TrainingPanel,
    ResultsPanel,
)


class MLStudioApp(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)

        self._setup_window()
        self._setup_lighting()
        self._setup_background_scene()

        self.disableMouse()

        # ---- Controller (pont Model <-> View) ----
        self.controller = AppController()
        self.controller.view = self

        # ---- Indicateur 3D vivant (coin supérieur droit), réagit à
        # l'état d'entraînement : utilisation réelle des capacités 3D
        # de Panda3D plutôt qu'une simple icône statique ----
        try:
            self.indicator3d = Indicator3D(self)
        except Exception:
            self.indicator3d = None

        # ---- Panels (View) ----
        self.panels = {}
        self.current_panel = None
        self._build_panels()
        self.show_panel("home")

        self.accept("escape", self.userExit)

    # ------------------------------------------------------------------
    def _setup_window(self):
        r, g, b, a = theme.WINDOW_BG
        self.set_background_color(r, g, b, a)
        props = WindowProperties()
        props.setTitle("ML Studio 3D - Machine Learning accessible à tous")
        props.setSize(1280, 800)
        self.win.requestProperties(props)

    def _setup_lighting(self):
        alight = AmbientLight("ambient")
        alight.setColor(Vec4(0.85, 0.85, 0.85, 1))
        alnp = self.render.attachNewNode(alight)
        self.render.setLight(alnp)

        dlight = DirectionalLight("directional")
        dlight.setColor(Vec4(0.9, 0.9, 0.9, 1))
        dlnp = self.render.attachNewNode(dlight)
        dlnp.setHpr(45, -45, 0)
        self.render.setLight(dlnp)

    def _setup_background_scene(self):
        """Décor 3D purement esthétique, discret, place derrière l'interface 2D."""
        self.bg_cube = make_wireframe_cube(size=8)
        self.bg_cube.reparentTo(self.render)
        self.bg_cube.setPos(0, 55, 0)
        self.bg_cube.setTransparency(TransparencyAttrib.MAlpha)
        self.bg_cube.setColorScale(1, 1, 1, 0.35)

        self.particles = make_floating_particles(n_points=150, spread=60)
        self.particles.reparentTo(self.render)
        self.particles.setTransparency(TransparencyAttrib.MAlpha)
        self.particles.setColorScale(1, 1, 1, 0.4)

        self.taskMgr.add(self._rotate_bg, "rotate_bg_task")

    def _rotate_bg(self, task):
        dt = globalClock.getDt()
        self.bg_cube.setH(self.bg_cube.getH() + 4 * dt)
        self.bg_cube.setP(self.bg_cube.getP() + 1.5 * dt)
        return Task.cont

    # ------------------------------------------------------------------
    def _build_panels(self):
        self.panels["home"] = HomePanel(self)
        self.panels["upload"] = UploadPanel(self)
        self.panels["dashboard"] = DashboardPanel(self)
        self.panels["preprocessing"] = PreprocessingPanel(self)
        self.panels["training"] = TrainingPanel(self)
        self.panels["results"] = ResultsPanel(self)

    def show_panel(self, name):
        if self.current_panel is not None:
            self.current_panel.hide()
        self.current_panel = self.panels[name]
        self.current_panel.show()
