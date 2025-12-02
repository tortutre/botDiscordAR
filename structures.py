from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Optional, Dict, List, Tuple


@dataclass
class NodeCommande:
    """
    Représente une entrée d'historique de commande.
    
    """
    user_id: int
    command: str
    timestamp: str


class HistoriqueCommandes:
    """
    Gestion simple et lisible de l'historique des commandes.
    
    """

    def __init__(self) -> None:
        self._commands: List[NodeCommande] = []
        self.size: int = 0  # Attribut public pour compatibilité

    def ajouter_commande(self, user_id: int, command: str, timestamp: str) -> None:
        """Ajoute une commande en tête (plus récente en index 0)."""
        entry = NodeCommande(user_id=user_id, command=command, timestamp=timestamp)
        self._commands.insert(0, entry)
        self.size = len(self._commands)

    def get_derniere_commande(self) -> Optional[Dict[str, object]]:
        """Retourne la commande la plus récente sous forme de dict, ou None."""
        if not self._commands:
            return None
        head = self._commands[0]
        return {'user_id': head.user_id, 'command': head.command, 'timestamp': head.timestamp}

    def get_commandes_utilisateur(self, user_id: int) -> List[Dict[str, str]]:
        """Retourne la liste (newest-first) des commandes pour un user_id."""
        result: List[Dict[str, str]] = []
        for entry in self._commands:
            if entry.user_id == user_id:
                result.append({'command': entry.command, 'timestamp': entry.timestamp})
        return result

    def vider_historique(self) -> None:
        """Vide tout l'historique."""
        self._commands.clear()
        self.size = 0

    def vider_historique_utilisateur(self, user_id: int) -> None:
        """Supprime toutes les entrées d'un utilisateur donné."""
        if not self._commands:
            return
        self._commands = [e for e in self._commands if e.user_id != user_id]
        self.size = len(self._commands)

    def to_dict(self) -> List[Dict[str, object]]:
        """Prépare une représentation sérialisable en JSON (liste de dicts, newest-first)."""
        return [asdict(entry) for entry in self._commands]

    def from_dict(self, data: List[Dict[str, object]]) -> None:
        """Reconstruit l'historique à partir d'une liste de dicts (expected newest-first)."""
        self._commands = [NodeCommande(item['user_id'], item['command'], item['timestamp']) for item in data]
        self.size = len(self._commands)


# ===== Arbre de discussion =====

class NodeArbre:
    """
    Nœud de l'arbre de discussion.

    """

    def __init__(self, question: Optional[str], reponses: Optional[List[str]] = None, conclusion: Optional[str] = None) -> None:
        self.question: Optional[str] = question
        self.conclusion: Optional[str] = conclusion
        self.enfants: Dict[str, Optional[NodeArbre]] = {}
        if reponses:
            for r in reponses:
                self.enfants[r.lower()] = None

    def ajouter_enfant(self, reponse: str, noeud: NodeArbre) -> None:
        """Ajoute un nœud enfant correspondant à une réponse."""
        self.enfants[reponse.lower()] = noeud

    def est_feuille(self) -> bool:
        """Vérifie si le nœud est une feuille (nœud terminal avec conclusion)."""
        return self.conclusion is not None

    def get_enfant(self, reponse: str) -> Optional[NodeArbre]:
        """Récupère le nœud enfant correspondant à une réponse."""
        return self.enfants.get(reponse.lower())


class ArbreDiscussion:
    """
    Arbre de discussion simple pour guider un utilisateur.
    """

    def __init__(self) -> None:
        self.racine = self._construire_arbre()
        self.sessions_utilisateurs: Dict[int, NodeArbre] = {}

    def _construire_arbre(self) -> NodeArbre:
        """ Construit l'arbre de discussion (orientation professionnelle dans la tech)."""
        # Racine
        racine = NodeArbre(
            "Bonjour ! Je vais t'aider à t'orienter dans le monde de la tech. \n"
            "Tu préfères travailler sur quoi ?\n"
            "Réponds : **web**, **mobile**, **data** ou **jeux**",
            ["web", "mobile", "data", "jeux"]
        )

        # Branche web
        node_web = NodeArbre(
            "Super choix ! Le développement web est très demandé. \n"
            "Tu préfères le **frontend** (interface utilisateur), le **backend** (serveur/logique) ou le **fullstack** (les deux) ?",
            ["frontend", "backend", "fullstack"]
        )

        node_frontend = NodeArbre(
            "Le frontend, c'est créer de belles interfaces ! \n"
            "Tu aimes créer des designs visuels et interactifs ?\nRéponds : **oui** ou **non**",
            ["oui", "non"]
        )
        node_frontend.ajouter_enfant("oui", NodeArbre(None, conclusion=" **Développeur Frontend** est fait pour toi !\n Apprends : HTML, CSS, JavaScript\n Frameworks : React, Vue.js ou Angular\n Métiers : Frontend Developer, UI Developer"))
        node_frontend.ajouter_enfant("non", NodeArbre(None, conclusion=" Peut-être que l'**UX/UI Design** ou le **Backend** te conviendrait mieux !\nUtilise !reset pour recommencer."))

        node_backend = NodeArbre(None, conclusion=" **Développeur Backend** est ton domaine !\n Apprends : Python, Node.js, Java ou C#\n Frameworks : Django, Express, Spring Boot\n Bases de données : SQL, MongoDB\n Métiers : Backend Developer, API Developer")
        node_fullstack = NodeArbre(None, conclusion=" **Développeur Fullstack** - Le meilleur des deux mondes !\n Tu dois maîtriser à la fois Frontend ET Backend\n Stack populaire : React + Node.js + MongoDB\n Métiers : Fullstack Developer, Software Engineer")

        node_web.ajouter_enfant("frontend", node_frontend)
        node_web.ajouter_enfant("backend", node_backend)
        node_web.ajouter_enfant("fullstack", node_fullstack)

        # Branche mobile
        node_mobile = NodeArbre("Le développement mobile, c'est passionnant ! \n Tu veux développer pour **iOS**, **Android** ou **les deux** ?", ["ios", "android", "les deux"])
        node_mobile.ajouter_enfant("ios", NodeArbre(None, conclusion=" **Développeur iOS** - Swift, Xcode, SwiftUI "))
        node_mobile.ajouter_enfant("android", NodeArbre(None, conclusion=" **Développeur Android** - Kotlin/Java, Android Studio "))
        node_mobile.ajouter_enfant("les deux", NodeArbre(None, conclusion=" **Mobile Cross-Platform** - Flutter ou React Native "))

        # Branche data
        node_data = NodeArbre("La data, c'est l'or du 21e siècle ! \nTu préfères **analyser** les données ou créer des modèles d'**IA** ?", ["analyser", "ia"])
        node_data.ajouter_enfant("analyser", NodeArbre(None, conclusion=" **Data Analyst** - Python (pandas), SQL, visualisation"))
        node_data.ajouter_enfant("ia", NodeArbre(None, conclusion=" **Data Scientist / ML Engineer** - TensorFlow, PyTorch, Scikit-learn"))

        # Branche jeux
        node_jeux = NodeArbre("Le game dev, c'est créatif et technique ! \nTu veux créer des jeux en **2D** ou en **3D** ?", ["2d", "3d"])
        node_jeux.ajouter_enfant("2d", NodeArbre(None, conclusion=" **Game Developer 2D** - Unity/Godot/GameMaker"))
        node_jeux.ajouter_enfant("3d", NodeArbre(None, conclusion=" **Game Developer 3D** - Unreal/Unity, 3D workflows"))

        # Connecter à la racine
        racine.ajouter_enfant("web", node_web)
        racine.ajouter_enfant("mobile", node_mobile)
        racine.ajouter_enfant("data", node_data)
        racine.ajouter_enfant("jeux", node_jeux)

        return racine

    def demarrer_session(self, user_id: int) -> Optional[str]:
        """Démarre une nouvelle session de discussion pour un utilisateur."""
        self.sessions_utilisateurs[user_id] = self.racine
        return self.racine.question

    def reset_session(self, user_id: int) -> Optional[str]:
        """Réinitialise la session d'un utilisateur (recommence depuis la racine)."""
        return self.demarrer_session(user_id)

    def traiter_reponse(self, user_id: int, reponse: str) -> Tuple[Optional[str], Optional[str]]:
        """Traite la réponse d'un utilisateur et avance dans l'arbre."""
        if user_id not in self.sessions_utilisateurs:
            return None, " Tu n'as pas de session active. Utilise **!help** pour commencer."

        noeud_actuel = self.sessions_utilisateurs[user_id]
        if noeud_actuel.est_feuille():
            del self.sessions_utilisateurs[user_id]
            return None, " Discussion déjà terminée. Utilise **!reset** pour recommencer."

        noeud_suivant = noeud_actuel.get_enfant(reponse)
        if noeud_suivant is None:
            reponses_possibles = ", ".join([f"**{r}**" for r in noeud_actuel.enfants.keys()])
            return noeud_actuel.question, f" Réponse invalide. Choisis parmi : {reponses_possibles}"

        # Mettre à jour la session
        self.sessions_utilisateurs[user_id] = noeud_suivant
        if noeud_suivant.est_feuille():
            del self.sessions_utilisateurs[user_id]
            return None, noeud_suivant.conclusion
        return noeud_suivant.question, None

    def chercher_sujet(self, sujet: str) -> bool:
        """Parcourt l'arbre pour vérifier si un sujet existe."""
        sujet = sujet.lower()
        return self._recherche_recursive(self.racine, sujet)

    def _recherche_recursive(self, noeud: Optional[NodeArbre], sujet: str) -> bool:
        """Fonction récursive pour parcourir l'arbre et chercher un sujet."""
        if noeud is None:
            return False
        if noeud.question and sujet in noeud.question.lower():
            return True
        if noeud.conclusion and sujet in noeud.conclusion.lower():
            return True
        for reponse in noeud.enfants.keys():
            if sujet in reponse:
                return True
        for enfant in noeud.enfants.values():
            if enfant and self._recherche_recursive(enfant, sujet):
                return True
        return False

    def get_session_active(self, user_id: int) -> bool:
        """Vérifie si un utilisateur a une session active."""
        return user_id in self.sessions_utilisateurs