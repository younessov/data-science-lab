"""
Point d'entree principal de l'application ML Studio 3D.

Architecture : Layered Architecture + MVC
    view/        -> Interface Panda3D (DirectGUI) : Upload, Dashboard,
                     Pretraitement, Entrainement, Resultats
    controller/  -> AppController : orchestre les echanges View <-> Model
    model/       -> Logique ML pure (pandas / scikit-learn), independante
                     de Panda3D

Lancer avec :
    python main.py
"""

from view.app import MLStudioApp

if __name__ == "__main__":
    app = MLStudioApp()
    app.run()
