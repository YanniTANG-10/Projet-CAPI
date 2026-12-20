"""Interface graphique du walking skeleton de Planning Poker."""

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk
from tkinter import font as tkfont

from game import (
    AVAILABLE_RULES,
    COFFEE,
    QUESTION,
    Session,
    get_rule,
    load_backlog,
    load_session,
    validate_player_count,
    validate_players,
)

# Palette : uniquement du visuel, aucune logique ne dépend de ces valeurs.
BG = "#f3f4f8"
CARD = "#ffffff"
TEXT = "#1f2937"
MUTED = "#6b7280"
ACCENT = "#4f46e5"
ACCENT_HOVER = "#4338ca"
ACCENT_PRESSED = "#3730a3"
BORDER = "#d9dce6"
ERROR = "#b91c1c"
SUCCESS = "#15803d"

CARDS = {value: str(value) for value in (0, 1, 2, 3, 5, 8, 13, 20, 40, 100)}
CARDS.update({QUESTION: "?", COFFEE: "Café"})


class PlanningPokerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.session: Session | None = None
        self.votes: list[int] = []
        root.title("Planning Poker")
        root.geometry("760x820")
        root.minsize(620, 700)
        root.configure(bg=BG)
        self.font_family = tkfont.nametofont("TkDefaultFont").actual("family")
        self.apply_theme()

        self.player_count = tk.StringVar(value="2")
        self.rule_name = tk.StringVar(value=AVAILABLE_RULES[0].name)
        self.backlog_path = tk.StringVar(
            value=str(Path(__file__).resolve().parent.parent / "exemples" / "backlog.json")
        )
        self.status = tk.StringVar(value="Préparez votre session pour commencer.")
        self.players_summary = tk.StringVar()
        self.progress = tk.StringVar()
        self.feature_title = tk.StringVar()
        self.vote_prompt = tk.StringVar()

        content = ttk.Frame(root, padding=28, style="App.TFrame")
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=1)
        ttk.Label(content, text="Planning Poker", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            content,
            text="Estimez un backlog ensemble.",
            style="Subtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(4, 22))

        self.menu = ttk.Frame(content, style="App.TFrame")
        self.menu.grid(row=2, column=0, sticky="ew")
        self.menu.columnconfigure(0, weight=1)

        players = ttk.LabelFrame(
            self.menu, text="Joueurs", padding=18, style="Card.TLabelframe"
        )
        players.grid(row=0, column=0, sticky="ew")
        players.columnconfigure(1, weight=1)
        ttk.Label(players, text="Nombre de joueurs", style="Card.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Entry(
            players, textvariable=self.player_count, width=8, justify="center"
        ).grid(row=0, column=1, sticky="w", padx=12)
        ttk.Label(
            players, text="Pseudos — un joueur par ligne", style="CardMuted.TLabel"
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(16, 6))
        self.nicknames = tk.Text(
            players,
            height=5,
            font=(self.font_family, 13),
            wrap="word",
            bg=CARD,
            fg=TEXT,
            insertbackground=TEXT,
            selectbackground="#c7d2fe",
            relief="flat",
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT,
            padx=10,
            pady=8,
        )
        self.nicknames.grid(row=2, column=0, columnspan=2, sticky="ew")

        rule = ttk.LabelFrame(
            self.menu, text="Règle de validation", padding=18, style="Card.TLabelframe"
        )
        rule.grid(row=1, column=0, sticky="ew", pady=(16, 0))
        rule.columnconfigure(0, weight=1)
        ttk.Combobox(
            rule,
            textvariable=self.rule_name,
            values=[r.name for r in AVAILABLE_RULES],
            state="readonly",
        ).grid(row=0, column=0, sticky="ew")

        backlog = ttk.LabelFrame(
            self.menu, text="Backlog JSON", padding=18, style="Card.TLabelframe"
        )
        backlog.grid(row=2, column=0, sticky="ew", pady=16)
        backlog.columnconfigure(0, weight=1)
        ttk.Entry(backlog, textvariable=self.backlog_path).grid(
            row=0, column=0, sticky="ew"
        )
        ttk.Button(
            backlog,
            text="Parcourir…",
            command=self.choose_backlog,
            style="Secondary.TButton",
        ).grid(row=0, column=1, padx=(10, 0))
        ttk.Button(
            self.menu,
            text="Démarrer la session",
            command=self.start_session,
            style="Accent.TButton",
        ).grid(row=3, column=0, sticky="ew")
        ttk.Button(
            self.menu,
            text="Reprendre une partie…",
            command=self.resume_session,
            style="Secondary.TButton",
        ).grid(row=4, column=0, sticky="ew", pady=(8, 0))
        self.status_label = ttk.Label(
            content, textvariable=self.status, wraplength=550, style="Status.TLabel"
        )
        self.status_label.grid(row=3, column=0, sticky="w", pady=12)
        self.status.trace_add("write", self.update_status_color)

        self.build_play_area(content)

    def build_play_area(self, content):
        self.play_area = ttk.LabelFrame(
            content, text="Estimation", padding=18, style="Card.TLabelframe"
        )
        self.play_area.grid(row=2, column=0, sticky="ew")
        self.play_area.columnconfigure(0, weight=1)
        self.play_area.grid_remove()

        ttk.Label(
            self.play_area,
            textvariable=self.players_summary,
            wraplength=510,
            style="CardMuted.TLabel",
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            self.play_area, textvariable=self.progress, style="CardMuted.TLabel"
        ).grid(row=1, column=0, sticky="w", pady=(12, 0))
        ttk.Label(
            self.play_area,
            textvariable=self.feature_title,
            wraplength=510,
            style="CardBold.TLabel",
        ).grid(row=2, column=0, sticky="w", pady=(4, 16))
        ttk.Label(
            self.play_area,
            textvariable=self.vote_prompt,
            wraplength=510,
            style="Card.TLabel",
        ).grid(row=3, column=0, sticky="w")

        self.cards = ttk.Frame(self.play_area, style="Cards.TFrame")
        self.cards.grid(row=4, column=0, sticky="ew", pady=(8, 0))
        for index, (value, label) in enumerate(CARDS.items()):
            row, column = divmod(index, 6)
            self.cards.columnconfigure(column, weight=1)
            ttk.Button(
                self.cards,
                text=label,
                width=5,
                command=lambda value=value: self.record_vote(value),
                style="Secondary.TButton",
            ).grid(row=row, column=column, sticky="ew", padx=3, pady=3)

        self.vote_results = ttk.Frame(self.play_area, style="Cards.TFrame")
        self.vote_results.grid(row=5, column=0, sticky="ew", pady=(8, 0))
        self.vote_results.columnconfigure(0, weight=1)
        self.revealed = tk.Text(
            self.vote_results,
            height=7,
            width=30,
            font=(self.font_family, 13),
            wrap="word",
            state="disabled",
            bg="#f9fafb",
            fg=TEXT,
            padx=12,
            pady=8,
        )
        self.revealed.grid(row=0, column=0, sticky="ew")
        scrollbar = ttk.Scrollbar(self.vote_results, command=self.revealed.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.revealed.configure(yscrollcommand=scrollbar.set)
        self.action_button = ttk.Button(self.play_area, style="Accent.TButton")
        self.action_button.grid(row=6, column=0, sticky="ew", pady=(14, 0))

    def apply_theme(self):
        """Thème visuel de la fenêtre (couleurs, polices, boutons)."""
        style = ttk.Style(self.root)
        style.theme_use("clam")
        fam = self.font_family
        self.root.option_add("*TCombobox*Listbox.font", (fam, 11))
        style.configure(".", font=(fam, 11), background=BG, foreground=TEXT)
        style.configure("App.TFrame", background=BG)
        style.configure("Cards.TFrame", background=CARD)
        style.configure("Title.TLabel", background=BG, foreground=TEXT, font=(fam, 26, "bold"))
        style.configure("Subtitle.TLabel", background=BG, foreground=MUTED, font=(fam, 12))
        style.configure("Status.TLabel", background=BG, foreground=MUTED, font=(fam, 11))
        style.configure(
            "Card.TLabelframe", background=CARD, bordercolor=BORDER, borderwidth=1, relief="solid"
        )
        style.configure(
            "Card.TLabelframe.Label", background=CARD, foreground=ACCENT, font=(fam, 11, "bold")
        )
        style.configure("Card.TLabel", background=CARD, foreground=TEXT)
        style.configure("CardMuted.TLabel", background=CARD, foreground=MUTED)
        style.configure("CardBold.TLabel", background=CARD, foreground=TEXT, font=(fam, 11, "bold"))
        style.configure(
            "TEntry", fieldbackground=CARD, bordercolor=BORDER, lightcolor=BORDER,
            darkcolor=BORDER, padding=6,
        )
        style.map(
            "TEntry",
            bordercolor=[("focus", ACCENT)],
            lightcolor=[("focus", ACCENT)],
            darkcolor=[("focus", ACCENT)],
        )
        style.configure(
            "TCombobox", fieldbackground=CARD, background=CARD, bordercolor=BORDER,
            arrowcolor=ACCENT, padding=6,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", CARD)],
            selectbackground=[("readonly", CARD)],
            selectforeground=[("readonly", TEXT)],
            bordercolor=[("focus", ACCENT)],
        )
        style.configure(
            "Accent.TButton", background=ACCENT, foreground="#ffffff", font=(fam, 12, "bold"),
            padding=(16, 11), borderwidth=0, focusthickness=0, focuscolor=ACCENT,
        )
        style.map(
            "Accent.TButton",
            background=[("pressed", ACCENT_PRESSED), ("active", ACCENT_HOVER)],
            foreground=[("disabled", "#e5e7eb")],
        )
        style.configure(
            "Secondary.TButton", background="#eef0f7", foreground=TEXT, padding=(12, 7),
            bordercolor=BORDER, borderwidth=1, focusthickness=0,
        )
        style.map(
            "Secondary.TButton",
            background=[("pressed", "#dfe3f0"), ("active", "#e6e9f4")],
        )

    def update_status_color(self, *_):
        """Colore le message d'état : rouge pour une erreur, vert pour un succès."""
        text = self.status.get()
        if text.startswith(("Erreur", "Saisissez", "Choisissez")):
            color = ERROR
        elif text.startswith(
            ("Session prête", "Partie reprise", "Sauvegarde enregistrée", "Export enregistré")
        ):
            color = SUCCESS
        else:
            color = MUTED
        self.status_label.configure(foreground=color)

    def choose_backlog(self):
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Choisir un backlog",
            filetypes=[("Fichiers JSON", "*.json"), ("Tous les fichiers", "*")],
        )
        if path:
            self.backlog_path.set(path)

    def start_session(self):
        try:
            count = int(self.player_count.get())
        except ValueError:
            self.status.set("Saisissez un nombre entier de joueurs.")
            return

        try:
            validate_player_count(count)
            names = [line.strip() for line in self.nicknames.get("1.0", "end-1c").splitlines()]
            if len(names) != count:
                self.status.set(f"Saisissez exactement {count} pseudos, un par ligne.")
                return
            players = validate_players(names)
        except ValueError as error:
            self.status.set(f"Erreur : {error}")
            return

        if not self.backlog_path.get().strip():
            self.status.set("Choisissez un fichier JSON.")
            return
        try:
            backlog = load_backlog(Path(self.backlog_path.get()).expanduser())
            rule = get_rule(self.rule_name.get())
        except ValueError as error:
            self.status.set(f"Erreur : {error}")
            return

        self.open_session(Session(players, backlog, rule))

    def open_session(self, session: Session):
        self.session = session
        self.players_summary.set(f"{', '.join(session.players)} · {session.rule.name}")
        self.menu.grid_remove()
        self.play_area.grid()
        self.show_round()
        self.status.set("Session prête.")

    def resume_session(self):
        path = filedialog.askopenfilename(
            parent=self.root,
            title="Ouvrir une sauvegarde",
            filetypes=[("Fichiers JSON", "*.json")],
        )
        if not path:
            return
        try:
            session = load_session(Path(path))
        except ValueError as error:
            self.status.set(f"Erreur de lecture de la sauvegarde : {error}")
            return
        self.open_session(session)
        self.status.set(f"Partie reprise : {Path(path).name}")

    def show_round(self):
        session = self.session
        feature = session.current_feature
        self.votes.clear()
        self.progress.set(
            f"Fonctionnalité {len(session.estimates) + 1} / {len(session.backlog)}"
            f" · Tour {session.round_number}"
        )
        self.feature_title.set(f"{feature['id']} — {feature['titre']}")
        self.vote_results.grid_remove()
        self.prepare_vote()
        self.status.set("")

    def prepare_vote(self):
        player = self.session.players[len(self.votes)]
        self.cards.grid_remove()
        self.vote_prompt.set(f"Passez l’appareil à {player}.")
        self.set_action("Commencer mon vote", self.begin_vote)

    def begin_vote(self):
        player = self.session.players[len(self.votes)]
        self.vote_prompt.set(f"À {player} de choisir une carte.")
        self.action_button.grid_remove()
        self.cards.grid()
        self.status.set("")

    def record_vote(self, value: int):
        players = self.session.players
        if len(self.votes) >= len(players):
            return
        self.votes.append(value)
        if len(self.votes) < len(players):
            self.prepare_vote()
            self.status.set("Vote enregistré.")
            return
        self.cards.grid_remove()
        self.vote_prompt.set("Tous les joueurs ont voté.")
        self.status.set("")
        self.set_action("Révéler les votes", self.reveal_votes)

    def reveal_votes(self):
        session = self.session
        self.revealed.configure(state="normal")
        self.revealed.delete("1.0", "end")
        votes = "\n".join(
            f"{player} : {CARDS[vote]}" for player, vote in zip(session.players, self.votes)
        )
        self.revealed.insert("1.0", votes)
        self.revealed.yview_moveto(0)
        self.revealed.configure(state="disabled")
        self.vote_results.grid()

        estimate = session.resolve_round(self.votes)
        if estimate == COFFEE:
            self.vote_prompt.set("Tous les joueurs ont choisi la carte café.")
            self.set_action("Enregistrer la partie…", self.save_session)
            self.save_session()
        elif estimate is None:
            if QUESTION in self.votes:
                self.vote_prompt.set("Carte « ? » jouée. Clarifiez le besoin, puis revotez.")
            else:
                self.vote_prompt.set("Estimation non validée. Discutez, puis revotez.")
            self.set_action("Relancer le vote", self.show_round)
        else:
            self.vote_prompt.set(f"Estimation retenue : {estimate}")
            if session.current_feature is None:
                self.vote_prompt.set(f"Estimation retenue : {estimate}. Backlog terminé.")
                self.set_action("Exporter les estimations…", self.export_results)
                self.export_results()
            else:
                self.set_action("Fonctionnalité suivante", self.show_round)

    def export_results(self):
        path = self.write_session_file(
            "Exporter les estimations", "estimations.json", self.session.export_results
        )
        if path is not None:
            self.status.set(f"Export enregistré : {path}")
            self.set_action("Retour au menu", self.return_to_menu)

    def save_session(self):
        path = self.write_session_file(
            "Enregistrer la partie", "sauvegarde.json", self.session.save
        )
        if path is not None:
            self.return_to_menu()
            self.status.set(f"Sauvegarde enregistrée : {path}")

    def write_session_file(self, title, initial_name, write):
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title=title,
            initialfile=initial_name,
            defaultextension=".json",
            filetypes=[("Fichiers JSON", "*.json")],
        )
        if not path:
            return None
        path = Path(path)
        try:
            write(path)
        except (OSError, ValueError) as error:
            self.status.set(f"Erreur d’enregistrement : {error}")
            return None
        return path

    def set_action(self, label, command):
        self.action_button.configure(text=label, command=command)
        self.action_button.grid()

    def return_to_menu(self):
        self.session = None
        self.votes.clear()
        self.play_area.grid_remove()
        self.menu.grid()
        self.status.set("Préparez votre session pour commencer.")


def main():
    root = tk.Tk()
    PlanningPokerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
