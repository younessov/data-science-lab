"""
Indicator3D
-----------
Un véritable petit viewport 3D (DisplayRegion + caméra dédiées),
distinct de l'interface 2D, qui tourne doucement au repos et
s'accélère + change de couleur pendant l'entraînement d'un modèle.
C'est une utilisation authentique des capacités 3D de Panda3D, pas une
image ou une icône statique.
"""

from panda3d.core import Camera, NodePath, PerspectiveLens, AmbientLight, DirectionalLight, Vec4
from view.background import make_wireframe_cube
from view import theme


class Indicator3D:
    def __init__(self, app, region=(0.83, 0.985, 0.80, 0.955)):
        self.app = app
        self.active = False
        self._t = 0.0

        self.region = app.win.makeDisplayRegion(*region)
        self.region.setSort(20)
        self.region.setClearColorActive(True)
        self.region.setClearColor(Vec4(*theme.WHITE))
        self.region.setClearDepthActive(True)

        self.scene = NodePath("indicator_scene")

        self.cam_node = Camera("indicator_cam")
        lens = PerspectiveLens()
        lens.setFov(40)
        self.cam_node.setLens(lens)
        self.cam_np = self.scene.attachNewNode(self.cam_node)
        self.cam_np.setPos(0, -9, 4)
        self.cam_np.lookAt(0, 0, 0)
        self.region.setCamera(self.cam_np)

        dlight = DirectionalLight("indicator_dlight")
        dlight.setColor(Vec4(0.9, 0.9, 0.9, 1))
        dlnp = self.scene.attachNewNode(dlight)
        dlnp.setHpr(30, -40, 0)
        self.scene.setLight(dlnp)

        alight = AmbientLight("indicator_ambient")
        alight.setColor(Vec4(0.6, 0.6, 0.6, 1))
        alnp = self.scene.attachNewNode(alight)
        self.scene.setLight(alnp)

        self.shape = make_wireframe_cube(size=2.2, color=theme.PEARL_AQUA)
        self.shape.reparentTo(self.scene)

        self.inner_shape = make_wireframe_cube(size=1.1, color=theme.ASH_GREY)
        self.inner_shape.reparentTo(self.scene)

        app.taskMgr.add(self._update, "indicator3d_update")

    def set_active(self, active):
        self.active = active

    def _update(self, task):
        dt = globalClock.getDt()
        self._t += dt
        speed = 90 if self.active else 18
        self.shape.setH(self.shape.getH() + speed * dt)
        self.shape.setP(self.shape.getP() + speed * 0.4 * dt)
        self.inner_shape.setH(self.inner_shape.getH() - speed * 1.3 * dt)
        self.inner_shape.setR(self.inner_shape.getR() + speed * 0.7 * dt)

        if self.active:
            pulse = 0.75 + 0.25 * abs(((self._t * 2.2) % 2.0) - 1.0)
            self.shape.setColorScale(pulse, pulse, pulse, 1)
        else:
            self.shape.setColorScale(1, 1, 1, 1)

        return task.cont

    def destroy(self):
        self.app.taskMgr.remove("indicator3d_update")
        self.scene.removeNode()
