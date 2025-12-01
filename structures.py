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
        # Attribut public utilisé par le reste du code (compatibilité)
        self.size: int = 0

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
        """Retourne la liste (newest-first) des commandes pour un `user_id`."""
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

    def from_dict(self, data: List[Dict[str, object]]) -> None:
        """Reconstruit l'historique à partir d'une liste de dicts (expected newest-first)."""
        self._commands = [NodeCommande(item['user_id'], item['command'], item['timestamp']) for item in data]
        self.size = len(self._commands)


# --- Arbre de discussion ---
class NodeArbre:
    """
    Nœud de l'arbre de discussion.

    - question: texte de la question à poser (None si nœud feuille)
    - conclusion: texte final si feuille (None sinon)
    - enfants: dict mapping réponse (lowercased) -> NodeArbre
    """

    def __init__(self, question: Optional[str], reponses: Optional[List[str]] = None, conclusion: Optional[str] = None) -> None:
        self.question: Optional[str] = question
        self.conclusion: Optional[str] = conclusion
        self.enfants: Dict[str, Optional[NodeArbre]] = {}
        if reponses:
            for r in reponses:
                self.enfants[r.lower()] = None

    def ajouter_enfant(self, reponse: str, noeud: 'NodeArbre') -> None:
        self.enfants[reponse.lower()] = noeud

    def est_feuille(self) -> bool:
        return self.conclusion is not None

    def get_enfant(self, reponse: str) -> Optional['NodeArbre']:
        return self.enfants.get(reponse.lower())


class ArbreDiscussion:
    """
    Arbre de discussion simple pour guider un utilisateur.

    API publique conservée :
    - demarrer_session(user_id) -> str (question)
    - reset_session(user_id) -> str
    - traiter_reponse(user_id, reponse) -> (question, message)
    - chercher_sujet(sujet) -> bool
    - get_session_active(user_id) -> bool
    """

    def __init__(self) -> None:
        self.racine = self._construire_arbre()
        self.sessions_utilisateurs: Dict[int, NodeArbre] = {}

    def _construire_arbre(self) -> NodeArbre:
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
        self.sessions_utilisateurs[user_id] = self.racine
        return self.racine.question

    def reset_session(self, user_id: int) -> Optional[str]:
        return self.demarrer_session(user_id)

    def traiter_reponse(self, user_id: int, reponse: str) -> Tuple[Optional[str], Optional[str]]:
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
        sujet = sujet.lower()
        return self._recherche_recursive(self.racine, sujet)

    def _recherche_recursive(self, noeud: Optional[NodeArbre], sujet: str) -> bool:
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
        return user_id in self.sessions_utilisateurs

from datetime import datetime


class NodeCommande:
    """
    Nœud d'une liste chaînée pour stocker une commande.
    Chaque nœud contient : user_id, commande, timestamp et un pointeur vers le suivant.
    """
    def __init__(self, user_id, command, timestamp):
        self.user_id = user_id          # ID de l'utilisateur Discord
        self.command = command           # La commande exécutée (ex: "!help")
        self.timestamp = timestamp       # Date et heure d'exécution
        self.next = None                 # Pointeur vers le prochain nœud


class HistoriqueCommandes:
    """
    Liste chaînée pour gérer l'historique des commandes.
    """
    
    def __init__(self):
        self.head = None  # Tête de la liste (dernière commande ajoutée)
        self.size = 0     # Nombre total de commandes
    
    def ajouter_commande(self, user_id, command, timestamp):
        """
        Ajoute une nouvelle commande au début de la liste.
        """
        nouveau_noeud = NodeCommande(user_id, command, timestamp)
        nouveau_noeud.next = self.head  # Le nouveau nœud pointe vers l'ancienne tête
        self.head = nouveau_noeud       # La tête devient le nouveau nœud
        self.size += 1
    
    def get_derniere_commande(self):
        """
        Retourne la dernière commande ajoutée.
        """
        if self.head is None:
            return None
        
        return {
            'user_id': self.head.user_id,
            'command': self.head.command,
            'timestamp': self.head.timestamp
        }
    
    def get_commandes_utilisateur(self, user_id):
        """
        Parcourt la liste et retourne toutes les commandes d'un utilisateur.
        
        """
        commandes = []
        current = self.head
        
        # Parcourir toute la liste chaînée
        while current is not None:
            if current.user_id == user_id:
                commandes.append({
                    'command': current.command,
                    'timestamp': current.timestamp
                })
            current = current.next
        
        return commandes
    
    def vider_historique(self):
        """
        Vide complètement l'historique en supprimant la référence à la tête.
        """
        self.head = None
        self.size = 0
    
    def vider_historique_utilisateur(self, user_id):
        """
        Supprime toutes les commandes d'un utilisateur spécifique.
        
        """
        if self.head is None:
            return
        
        # Cas 1 : Supprimer les nœuds en tête qui correspondent à l'utilisateur
        while self.head is not None and self.head.user_id == user_id:
            self.head = self.head.next
            self.size -= 1
        
        # Cas 2 : Parcourir le reste de la liste
        current = self.head
        while current is not None and current.next is not None:
            if current.next.user_id == user_id:
                # Supprimer le nœud suivant
                current.next = current.next.next
                self.size -= 1
            else:
                current = current.next
    
    def to_dict(self):
        """
        Convertit l'historique en liste de dictionnaires pour la sauvegarde JSON.

        """
        commandes = []
        current = self.head
        
        while current is not None:
            commandes.append({
                'user_id': current.user_id,
                'command': current.command,
                'timestamp': current.timestamp
            })
            current = current.next
        
        return commandes
    
    def from_dict(self, data):
        """
        Reconstruit l'historique à partir d'une liste de dictionnaires.
        """
        self.vider_historique()
        
        # Inverser la liste pour reconstruire dans le bon ordre
        # (car on insère toujours en tête)
        for item in reversed(data):
            self.ajouter_commande(
                item['user_id'],
                item['command'],
                item['timestamp']
            )



# 2. SYSTÈME DE DISCUSSION (Arbre)

class NodeArbre:
    
    def __init__(self, question, reponses=None, conclusion=None):
        """
        Initialise un nœud de l'arbre.
        """
        self.question = question
        self.conclusion = conclusion
        self.enfants = {}  # Dictionnaire {réponse: NodeArbre}
        
        # Initialiser les clés des enfants (sans valeur pour l'instant)
        if reponses:
            for reponse in reponses:
                self.enfants[reponse.lower()] = None
    
    def ajouter_enfant(self, reponse, noeud):
        """
        Ajoute un nœud enfant correspondant à une réponse.
 
        """
        self.enfants[reponse.lower()] = noeud
    
    def est_feuille(self):
        """
        Vérifie si le nœud est une feuille (nœud terminal avec conclusion).
        """
        return self.conclusion is not None
    
    def get_enfant(self, reponse):
        """
        Récupère le nœud enfant correspondant à une réponse.

        """
        return self.enfants.get(reponse.lower())


class ArbreDiscussion:
    """
    Arbre de discussion pour le système de questionnaire.

    """
    
    def __init__(self):
        self.racine = self._construire_arbre()
        self.sessions_utilisateurs = {}  # {user_id: noeud_actuel}
    
    def _construire_arbre(self):
        """
        Construit l'arbre de discussion.
        Thème : Orientation professionnelle dans la tech
        
        Returns:
            NodeArbre: La racine de l'arbre
        """
        # ===== RACINE =====
        racine = NodeArbre(
            "Bonjour ! Je vais t'aider à t'orienter dans le monde de la tech. \n"
            "Tu préfères travailler sur quoi ?\n"
            "Réponds : **web**, **mobile**, **data** ou **jeux**",
            ["web", "mobile", "data", "jeux"]
        )
        
        # ===== BRANCHE WEB =====
        node_web = NodeArbre(
            "Super choix ! Le développement web est très demandé. \n"
            "Tu préfères le **frontend** (interface utilisateur), "
            "le **backend** (serveur/logique) ou le **fullstack** (les deux) ?",
            ["frontend", "backend", "fullstack"]
        )
        
        # Sous-branche Frontend
        node_frontend = NodeArbre(
            "Le frontend, c'est créer de belles interfaces ! \n"
            "Tu aimes créer des designs visuels et interactifs ?\n"
            "Réponds : **oui** ou **non**",
            ["oui", "non"]
        )
        node_frontend.ajouter_enfant("oui", NodeArbre(
            None,
            conclusion=" **Développeur Frontend** est fait pour toi !\n"
                      " Apprends : HTML, CSS, JavaScript\n"
                      " Frameworks : React, Vue.js ou Angular\n"
                      " Métiers : Frontend Developer, UI Developer"
        ))
        node_frontend.ajouter_enfant("non", NodeArbre(
            None,
            conclusion=" Peut-être que l'**UX/UI Design** ou le **Backend** te conviendrait mieux !\n"
                      "Utilise !reset pour recommencer."
        ))
        
        # Sous-branche Backend
        node_backend = NodeArbre(
            None,
            conclusion=" **Développeur Backend** est ton domaine !\n"
                      " Apprends : Python, Node.js, Java ou C#\n"
                      " Frameworks : Django, Express, Spring Boot\n"
                      " Bases de données : SQL, MongoDB\n"
                      " Métiers : Backend Developer, API Developer"
        )
        
        # Sous-branche Fullstack
        node_fullstack = NodeArbre(
            None,
            conclusion=" **Développeur Fullstack** - Le meilleur des deux mondes !\n"
                      " Tu dois maîtriser à la fois Frontend ET Backend\n"
                      " Stack populaire : React + Node.js + MongoDB\n"
                      " Métiers : Fullstack Developer, Software Engineer"
        )
        
        node_web.ajouter_enfant("frontend", node_frontend)
        node_web.ajouter_enfant("backend", node_backend)
        node_web.ajouter_enfant("fullstack", node_fullstack)
        
        # ===== BRANCHE MOBILE =====
        node_mobile = NodeArbre(
            "Le développement mobile, c'est passionnant ! \n"
            "Tu veux développer pour **iOS**, **Android** ou **les deux** ?",
            ["ios", "android", "les deux"]
        )
        
        node_mobile.ajouter_enfant("ios", NodeArbre(
            None,
            conclusion=" **Développeur iOS** - Bienvenue dans l'écosystème Apple !\n"
                      " Langage : Swift (et SwiftUI pour l'interface)\n"
                      " Outils : Xcode, TestFlight\n"
                      " Métiers : iOS Developer, Mobile Engineer"
        ))
        
        node_mobile.ajouter_enfant("android", NodeArbre(
            None,
            conclusion=" **Développeur Android** - L'OS le plus utilisé au monde !\n"
                      " Langage : Kotlin (moderne) ou Java\n"
                      " Outils : Android Studio, Jetpack Compose\n"
                      " Métiers : Android Developer, Mobile Engineer"
        ))
        
        node_mobile.ajouter_enfant("les deux", NodeArbre(
            None,
            conclusion=" **Développeur Mobile Cross-Platform** - Une app, deux OS !\n"
                      " Frameworks : Flutter (Dart) ou React Native (JavaScript)\n"
                      " Avantage : Un seul code pour iOS et Android\n"
                      " Métiers : Mobile Developer, Cross-Platform Developer"
        ))
        
        # ===== BRANCHE DATA =====
        node_data = NodeArbre(
            "La data, c'est l'or du 21e siècle ! \n"
            "Tu préfères **analyser** les données ou créer des modèles d'**IA** ?",
            ["analyser", "ia"]
        )
        
        node_data.ajouter_enfant("analyser", NodeArbre(
            None,
            conclusion=" **Data Analyst** - Transforme les données en insights !\n"
                      " Outils : Python (pandas), SQL, Excel avancé\n"
                      " Visualisation : Power BI, Tableau, Matplotlib\n"
                      " Métiers : Data Analyst, Business Intelligence Analyst"
        ))
        
        node_data.ajouter_enfant("ia", NodeArbre(
            None,
            conclusion=" **Data Scientist / ML Engineer** - Crée l'IA de demain !\n"
                      " Langages : Python, R\n"
                      " Frameworks : TensorFlow, PyTorch, Scikit-learn\n"
                      " Métiers : Data Scientist, Machine Learning Engineer, AI Researcher"
        ))
        
        # ===== BRANCHE JEUX =====
        node_jeux = NodeArbre(
            "Le game dev, c'est créatif et technique ! \n"
            "Tu veux créer des jeux en **2D** ou en **3D** ?",
            ["2d", "3d"]
        )
        
        node_jeux.ajouter_enfant("2d", NodeArbre(
            None,
            conclusion=" **Game Developer 2D** - Crée des jeux rétro ou indies !\n"
                      " Moteurs : Unity (C#), Godot (GDScript), GameMaker\n"
                      " Styles : Platformers, puzzles, RPG 2D\n"
                      " Métiers : 2D Game Developer, Indie Game Developer"
        ))
        
        node_jeux.ajouter_enfant("3d", NodeArbre(
            None,
            conclusion=" **Game Developer 3D** - Crée des expériences immersives !\n"
                      " Moteurs : Unreal Engine (C++), Unity (C#)\n"
                      " Spécialisations : FPS, RPG, simulation, VR\n"
                      " Métiers : 3D Game Developer, Gameplay Programmer"
        ))
        
        # ===== LIER LES BRANCHES À LA RACINE =====
        racine.ajouter_enfant("web", node_web)
        racine.ajouter_enfant("mobile", node_mobile)
        racine.ajouter_enfant("data", node_data)
        racine.ajouter_enfant("jeux", node_jeux)
        
        return racine
    
    def demarrer_session(self, user_id):
        """
        Démarre une nouvelle session de discussion pour un utilisateur.
        
        Args:
            user_id: ID de l'utilisateur Discord
            
        Returns:
            str: La première question à poser
        """
        self.sessions_utilisateurs[user_id] = self.racine
        return self.racine.question
    
    def reset_session(self, user_id):
        """
        Réinitialise la session d'un utilisateur (recommence depuis la racine).
        
        Args:
            user_id: ID de l'utilisateur Discord
            
        Returns:
            str: La première question
        """
        return self.demarrer_session(user_id)
    
    def traiter_reponse(self, user_id, reponse):
        """
        Traite la réponse d'un utilisateur et avance dans l'arbre.
        
        Args:
            user_id: ID de l'utilisateur
            reponse: La réponse de l'utilisateur
            
        Returns:
            tuple: (question_suivante, message_erreur_ou_conclusion)
        """
        if user_id not in self.sessions_utilisateurs:
            return None, " Tu n'as pas de session active. Utilise **!help** pour commencer."
        
        noeud_actuel = self.sessions_utilisateurs[user_id]
        
        # Vérifier si on est déjà à une feuille
        if noeud_actuel.est_feuille():
            del self.sessions_utilisateurs[user_id]
            return None, " Discussion déjà terminée. Utilise **!reset** pour recommencer."
        
        # Chercher l'enfant correspondant à la réponse
        noeud_suivant = noeud_actuel.get_enfant(reponse)
        
        if noeud_suivant is None:
            # Réponse invalide
            reponses_possibles = ", ".join([f"**{r}**" for r in noeud_actuel.enfants.keys()])
            return noeud_actuel.question, f" Réponse invalide. Choisis parmi : {reponses_possibles}"
        
        # Mettre à jour la position de l'utilisateur
        self.sessions_utilisateurs[user_id] = noeud_suivant
        
        # Si c'est une feuille, retourner la conclusion
        if noeud_suivant.est_feuille():
            del self.sessions_utilisateurs[user_id]
            return None, noeud_suivant.conclusion
        else:
            # Sinon, retourner la question suivante
            return noeud_suivant.question, None
    
    def chercher_sujet(self, sujet):
        """
        Parcourt l'arbre pour vérifier si un sujet existe.
        Utilise un parcours récursif en profondeur.
        
        Args:
            sujet: Le sujet à rechercher
            
        Returns:
            bool: True si le sujet existe dans l'arbre
        """
        return self._recherche_recursive(self.racine, sujet.lower())
    
    def _recherche_recursive(self, noeud, sujet):
        """
        Fonction récursive pour parcourir l'arbre.
        
        Args:
            noeud: Le nœud actuel
            sujet: Le sujet recherché (en minuscules)
            
        Returns:
            bool: True si trouvé
        """
        if noeud is None:
            return False
        
        # Chercher dans la question
        if noeud.question and sujet in noeud.question.lower():
            return True
        
        # Chercher dans la conclusion
        if noeud.conclusion and sujet in noeud.conclusion.lower():
            return True
        
        # Chercher dans les réponses possibles
        for reponse in noeud.enfants.keys():
            if sujet in reponse:
                return True
        
        # Recherche récursive dans tous les enfants
        for enfant in noeud.enfants.values():
            if enfant and self._recherche_recursive(enfant, sujet):
                return True
        
        return False
    
    def get_session_active(self, user_id):
        """
        Vérifie si un utilisateur a une session active.
        
        Args:
            user_id: ID de l'utilisateur
            
        Returns:
            bool: True si l'utilisateur a une session active
        """
        return user_id in self.sessions_utilisateurs