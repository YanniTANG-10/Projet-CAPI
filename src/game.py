"""Données de la session et chargement du backlog, sans interface."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import NamedTemporaryFile
minimumOfPlayers = 2
COFFEE = -1
QUESTION = -2


class ValidationRule:
    """Règle qui décide si les votes d'un tour valident l'estimation."""

    name = "Règle"

    def is_validated(self, votes: list, round_number: int = 1):
        """Renvoie l'estimation retenue, ou None si le tour n'est pas validé."""
        raise NotImplementedError


class StrictRule(ValidationRule):
    name = "Unanimité (stricte)"

    def is_validated(self, votes: list, round_number: int = 1):
        """Valide une estimation seulement quand tous les joueurs ont choisi la même valeur.

        `votes` contient les cartes jouées pendant le tour. 
        `round_number` indique le numéro du tour. La règle stricte exige l’unanimité à chaque tour.

        Renvoie la valeur commune si les votes sont unanimes et numériques,
        ou `None` si un nouveau vote est nécessaire. Lève `ValueError` si
        la liste des votes est vide.

        Table de décision R2, lignes 1, 2 et 6.
        """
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
        """Applique l’unanimité au premier tour, puis la médiane aux tours suivants.

        `votes` contient les cartes jouées pendant le tour. 
        `round_number` indique le numéro du tour, à partir de 1.

        Renvoie la valeur commune si le premier tour est unanime, ou la
        médiane à partir du deuxième tour. Avec un nombre pair de votes,
        la médiane retenue est la plus grande des deux valeurs centrales.
        Renvoie `None` si le premier tour est non unanime ou si une carte
        spéciale est jouée. Lève `ValueError` si la liste est vide.

        Table de décision R2, lignes 3 à 5.
        """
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
    players: list[str]
    backlog: list[dict[str, str]]
    rule: ValidationRule
    estimates: list[int] = field(default_factory=list)
    round_number: int = 1

    @property
    def current_feature(self) -> dict[str, str] | None:
        if len(self.estimates) == len(self.backlog):
            return None
        return self.backlog[len(self.estimates)]

    def resolve_round(self, votes: list[int]) -> int | None:
        """Traite un tour complet et met à jour la progression de la session.

        `votes` contient une carte par joueur pour la fonctionnalité courante.

        Renvoie l’estimation retenue et passe à la fonctionnalité suivante
        si la règle valide le tour. Renvoie `None` et incrémente le numéro
        du tour si les joueurs doivent revoter. Renvoie `COFFEE` si tous
        les joueurs choisissent Café. Dans ce cas, la progression est
        conservée pour que l’interface puisse enregistrer la partie.

        Lève `ValueError` si le backlog est terminé ou si le nombre de
        votes ne correspond pas au nombre de joueurs.

        Table de décision R2, lignes 7 et 8.
        """
        if self.current_feature is None:
            raise ValueError("Le backlog est déjà estimé.")
        if not votes or len(votes) != len(self.players):
            raise ValueError("Chaque joueur doit voter avant la révélation.")
        if all(vote == COFFEE for vote in votes):
            return COFFEE
        estimate = self.rule.is_validated(votes, self.round_number)
        if estimate is None:
            self.round_number += 1
        else:
            self.estimates.append(estimate)
            self.round_number = 1
        return estimate

    def export_results(self, path: Path):
        if self.current_feature is not None:
            raise ValueError("Terminez l’estimation du backlog avant de l’exporter.")
        _write_json(
            path,
            {
                "regle": self.rule.name,
                "fonctionnalites": [
                    {**feature, "difficulte": estimate}
                    for feature, estimate in zip(self.backlog, self.estimates)
                ],
            },
        )

    def save(self, path: Path):
        if self.current_feature is None:
            raise ValueError("Le backlog est déjà estimé.")
        _write_json(
            path,
            {
                "joueurs": self.players,
                "regle": self.rule.name,
                "fonctionnalites": self.backlog,
                "estimations": self.estimates,
                "index_courant": len(self.estimates),
                "tour": self.round_number,
            },
        )


def _write_json(path: Path, data: dict):
    content = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    temporary_path = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
            temporary.write(content)
        temporary_path.replace(path)
        temporary_path = None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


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
    return _validate_backlog(_read_json(path))


def load_session(path: Path) -> Session:
    data = _read_json(path)
    backlog = _validate_backlog(data)
    players = data.get("joueurs")
    if not isinstance(players, list) or any(not isinstance(name, str) for name in players):
        raise ValueError("La sauvegarde doit contenir une liste de pseudos.")
    players = validate_players(players)

    rule_name = data.get("regle")
    if not isinstance(rule_name, str):
        raise ValueError("La règle est absente de la sauvegarde.")
    rule = get_rule(rule_name)

    estimates = data.get("estimations")
    if not isinstance(estimates, list) or any(
        type(value) is not int or value < 0 for value in estimates
    ):
        raise ValueError("Les estimations de la sauvegarde doivent être des entiers positifs ou nuls.")
    index = data.get("index_courant")
    if type(index) is not int or index != len(estimates) or index >= len(backlog):
        raise ValueError("La progression de la sauvegarde est incohérente avec le backlog.")
    round_number = data.get("tour")
    if type(round_number) is not int or round_number < 1:
        raise ValueError("Le numéro de tour de la sauvegarde est invalide.")

    return Session(players, backlog, rule, estimates, round_number)


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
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


def _validate_backlog(data) -> list[dict[str, str]]:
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
        for field in ("id", "titre"):
            if not isinstance(feature.get(field), str) or not feature[field].strip():
                raise ValueError(f"Chaque fonctionnalité doit avoir un '{field}' non vide.")
    return features
