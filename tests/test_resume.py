import json
from pathlib import Path

from game import load_session


def test_sauvegarder_puis_reprendre_une_partie(tmp_path):
    exemple = Path(__file__).resolve().parents[1] / "exemples" / "sauvegarde.json"
    etat_attendu = json.loads(exemple.read_text(encoding="utf-8"))
    session = load_session(exemple)

    copie = tmp_path / "sauvegarde.json"
    session.save(copie)
    session_reprise = load_session(copie)

    assert session_reprise.players == etat_attendu["joueurs"]
    assert session_reprise.rule.name == etat_attendu["regle"]
    assert session_reprise.backlog == etat_attendu["fonctionnalites"]
    assert session_reprise.estimates == etat_attendu["estimations"]
    assert session_reprise.current_feature == etat_attendu["fonctionnalites"][
        etat_attendu["index_courant"]
    ]
    assert session_reprise.round_number == etat_attendu["tour"]
