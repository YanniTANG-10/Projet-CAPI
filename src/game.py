"""Données de la session et chargement du backlog, sans interface."""

import json
from dataclasses import dataclass, field
from pathlib import Path

minimumOfPlayers = 2

# Cartes du jeu. Les deux cartes speciales sont negatives : elles ne sont pas
# des estimations, elles declenchent un nouveau tour.
CAFE = -1
INTERRO = -2
CARDS = [0, 1, 2, 3, 5, 8, 13, 20, 40, 100, CAFE, INTERRO]


class ValidationRule:
    """Règle qui décide si les votes d'un tour valident l'estimation."""

    name = "Règle"

    def is_validated(self, votes: list, round_number: int = 1):
        """Renvoie l'estimation retenue, ou None si le tour n'est pas validé."""
        raise NotImplementedError


class StrictRule(ValidationRule):
    name = "Unanimité (stricte)"

    def is_validated(self, votes: list, round_number: int = 1):
        if not votes:
            raise ValueError("Votes non trouvables")
        for vote in votes:
            if vote < 0:
                return None
        for vote in votes:
            if vote != votes[0]:
                return None
        return votes[0]


class MedianRule(ValidationRule):
    name = "Médiane"

    def is_validated(self, votes: list, round_number: int = 1):
        if not votes:
            raise ValueError("Aucun vote à valider.")
        for vote in votes:
            if vote < 0:
                return None
        if round_number == 1:
            for vote in votes:
                if vote != votes[0]:
                    return None
            return votes[0]
        sorted_votes = sorted(votes)
        return sorted_votes[len(sorted_votes) // 2]


AVAILABLE_RULES = [StrictRule(), MedianRule()]


def get_rule(name: str) -> ValidationRule:
    for rule in AVAILABLE_RULES:
        if rule.name == name:
            return rule
    raise ValueError(f"Règle inconnue : {name}")


@dataclass
class Session:
    """État complet d'une partie"""

    players: list[str]
    backlog: list[dict[str, str]]
    rule: ValidationRule
    feature_index: int = 0 #Index pour parcour les features du backlog au lieu de les delete pour utilisation ultérieure
    round_number: int = 1
    votes: dict[str, int] = field(default_factory=dict) #votes enregistrés dans un dict pour garder le pseudo du voteur pour validation
    estimations: dict[str, int] = field(default_factory=dict) #vote d'une fonctionnalitée validée 

    # --- Avancement dans le backlog ---

    def is_finished(self) -> bool:
        """Vrai quand toutes les fonctionnalités ont reçu une estimation."""
        return self.feature_index >= len(self.backlog)

    def current_feature(self):
        """Fonctionnalité en cours d'estimation, ou None si la partie est finie."""
        if self.is_finished():
            return None
        return self.backlog[self.feature_index]

    # --- Vote en mode local (US-05) ---

    def has_voted(self, player: str) -> bool:
        """Vrai si ce joueur a déjà voté dans le tour courant, sans révéler sa carte."""
        return player in self.votes

    def current_player(self):
        """Prochain joueur qui doit voter, ou None si tout le monde a voté."""
        for player in self.players:
            if player not in self.votes:
                return player
        return None

    def all_votes_in(self) -> bool:
        """Vrai quand chaque joueur a posé sa carte."""
        return len(self.votes) == len(self.players)

    def record_vote(self, player: str, card: int) -> None:
        """Enregistre la carte d'un joueur pour le tour courant."""
        if self.is_finished():
            raise ValueError("La session est terminée, il n'y a plus rien à estimer.")
        if player not in self.players:
            raise ValueError(f"Joueur inconnu : {player}.")
        if player in self.votes:
            raise ValueError(f"{player} a déjà voté pour ce tour.")
        if card not in CARDS:
            raise ValueError(f"Carte invalide : {card}.")
        self.votes[player] = card

    def all_cafe(self) -> bool:
        """Vrai si tous les joueurs ont joué la carte café : il faut sauvegarder."""
        return self.all_votes_in() and all(card == CAFE for card in self.votes.values())

    def reveal(self):
        """Révèle les votes et applique la règleg
        Renvoie l'estimation retenue, ou None si un nouveau tour est nécessaire.
        On appelle impérativement all_cafe() pour ne pas perdre la progression en cas de carte café choisie par tous
        """
        if not self.all_votes_in():
            raise ValueError("Tous les joueurs n'ont pas encore voté.")
        votes = [self.votes[player] for player in self.players]
        estimation = self.rule.is_validated(votes, self.round_number)
        if estimation is None:
            self.round_number += 1
            self.votes = {}
            return None
        self.estimations[self.current_feature()["id"]] = estimation
        self.feature_index += 1
        self.round_number = 1
        self.votes = {}
        return estimation

    # --- Export et sauvegarde (US-13, US-03) ---

    def export_estimations(self, path: Path) -> None:
        """Écrit le backlog estimé : une difficulté par fonctionnalité, et la règle."""
        data = {
            "regle": self.rule.name,
            "fonctionnalites": [
                {
                    "id": feature["id"],
                    "titre": feature["titre"],
                    "difficulte": self.estimations.get(feature["id"]),
                }
                for feature in self.backlog
            ],
        }
        _write_json(path, data)

    def save_state(self, path: Path) -> None:
        """Sauvegarde l'avancement pour pouvoir reprendre la partie plus tard."""
        data = {
            "regle": self.rule.name,
            "joueurs": self.players,
            "backlog": self.backlog,
            "estimations": self.estimations,
            "fonctionnalite_courante": self.feature_index,
            "tour": self.round_number,
        }
        _write_json(path, data)


def validate_player_count(count: int) -> int:
    if count < minimumOfPlayers:
        raise ValueError(f"Un minimum de {minimumOfPlayers} joueurs est requis.")
    return count


def validate_players(players: list[str]) -> list[str]:
    """Vérifie le nombre, les pseudos vides et les doublons."""
    validate_player_count(len(players))
    cleaned = [name.strip() for name in players]
    if any(not name for name in cleaned):
        raise ValueError("Le pseudo ne peut pas être vide.")
    if len({name.lower() for name in cleaned}) != len(cleaned):
        raise ValueError("Les pseudos doivent être uniques.")
    return cleaned


def load_backlog(path: Path) -> list[dict[str, str]]:
    """Charge les fonctionnalités et vérifie leur structure."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise ValueError(f"Fichier introuvable : {path.name}. Vérifiez le nom ou sélectionnez un fichier existant.") from error
    except IsADirectoryError as error:
        raise ValueError("Le chemin désigne un dossier. Sélectionnez un fichier JSON.") from error
    except PermissionError as error:
        raise ValueError("Accès refusé. Choisissez un fichier que vous pouvez lire.") from error
    except OSError as error:
        raise ValueError("Impossible de lire ce fichier. Vérifiez qu’il est accessible.") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"JSON invalide à la ligne {error.lineno}, colonne {error.colno}. Vérifiez le contenu du fichier.") from error
    except UnicodeError as error:
        raise ValueError("Encodage invalide. Enregistrez le fichier en UTF-8.") from error

    if not isinstance(data, dict):
        raise ValueError("Le backlog doit être un objet JSON.")
    features = data.get("fonctionnalites")
    if not isinstance(features, list):
        raise ValueError("Le champ 'fonctionnalites' doit être une liste JSON.")
    if not features:
        raise ValueError("Le backlog est vide. Ajoutez au moins une fonctionnalité.")

    for feature in features:
        if not isinstance(feature, dict):
            raise ValueError("Chaque fonctionnalité doit être un objet JSON.")
        for champ in ("id", "titre"):
            if not isinstance(feature.get(champ), str) or not feature[champ].strip():
                raise ValueError(f"Chaque fonctionnalité doit avoir un '{champ}' non vide.")
    return features


def _write_json(path: Path, data: dict) -> None:
    """Écrit un JSON lisible en UTF-8, avec un message clair en cas d'échec."""
    try:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError as error:
        raise ValueError(f"Impossible d'écrire le fichier : {path.name}.") from error


def load_session(path: Path) -> Session:
    """Recharge une partie sauvegardée (US-02) et reprend là où elle s'était arrêtée."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise ValueError(f"Sauvegarde introuvable : {path.name}.") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"Sauvegarde illisible à la ligne {error.lineno}.") from error
    except OSError as error:
        raise ValueError("Impossible de lire la sauvegarde.") from error

    if not isinstance(data, dict):
        raise ValueError("La sauvegarde doit être un objet JSON.")
    for champ in ("regle", "joueurs", "backlog", "estimations", "fonctionnalite_courante", "tour"):
        if champ not in data:
            raise ValueError(f"Sauvegarde incomplète : le champ '{champ}' manque.")

    return Session(
        players=validate_players(data["joueurs"]),
        backlog=data["backlog"],
        rule=get_rule(data["regle"]),
        feature_index=data["fonctionnalite_courante"],
        round_number=data["tour"],
        estimations=data["estimations"],
    )
