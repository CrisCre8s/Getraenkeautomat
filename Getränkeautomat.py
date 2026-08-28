import tkinter as tk
from tkinter import ttk


class GetraenkeautomatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Getränkeautomat")
        self.root.geometry("800x500")

        # Zustand der Anwendung
        self.ausgewaehltes_getraenk = None
        self.eingeworfenes_geld = 0.00

        # Vorrat pro Getränk (Anzahl)
        self.vorrat = {
            "Cola": 5,
            "Wasser": 5,
            "Apfelschorle": 5,
            "Eistee": 5,
            "Kaffee": 5,
            "Energy": 5,
        }

        # Text, der im Display steht
        self.display_text = tk.StringVar()
        self.display_text.set("Bitte Getränk auswählen.")

        self.erstelle_oberflaeche()

    def erstelle_oberflaeche(self):
        # Linker Hauptbereich
        linker_bereich = ttk.Frame(self.root, padding=15)
        linker_bereich.grid(row=0, column=0, sticky="nsew")

        # Rechter Hauptbereich
        rechter_bereich = ttk.Frame(self.root, padding=15)
        rechter_bereich.grid(row=0, column=1, sticky="ns")

        # Fenster soll links flexibel breiter werden können
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)

        # Display
        display = ttk.Label(
            linker_bereich,
            textvariable=self.display_text,
            relief="solid",
            padding=15,
            width=45,
            anchor="w"
        )
        display.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 20))

        # Getränkebereich
        getraenke = [
            ("Cola", 1.50, ),
            ("Wasser", 1.00),
            ("Apfelschorle", 1.30),
            ("Eistee", 1.60),
            ("Kaffee", 2.00),
            ("Energy", 2.50)
        ]

        self.getraenke_buttons = {}

        for index, (name, preis) in enumerate(getraenke):
            zeile = index // 2
            spalte = index % 2

            button = ttk.Button(
                linker_bereich,
                text=f"{name}\n{preis:.2f} €\n {self.vorrat[name]}x",
                command=lambda n=name, p=preis: self.getraenk_auswaehlen(n, p)
            )
            button.grid(
                row=zeile + 1,
                column=spalte,
                sticky="nsew",
                padx=5,
                pady=5,
                ipadx=25,
                ipady=20
            )

            self.getraenke_buttons[name] = button

        # Rechte Seite: Geldeingabe
        ttk.Label(rechter_bereich, text="Geld einwerfen").grid(
            row=0,
            column=0,
            sticky="w",
            pady=(0, 5)
        )

        self.geld_eingabe = ttk.Entry(rechter_bereich, width=15)
        self.geld_eingabe.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        ttk.Button(
            rechter_bereich,
            text="Geld hinzufügen",
            command=self.geld_hinzufuegen
        ).grid(row=2, column=0, sticky="ew", pady=4)

        ttk.Button(
            rechter_bereich,
            text="Bezahlen",
            command=self.bezahlen
        ).grid(row=3, column=0, sticky="ew", pady=4)

        ttk.Button(
            rechter_bereich,
            text="Abbrechen",
            command=self.abbrechen
        ).grid(row=4, column=0, sticky="ew", pady=4)

        ttk.Separator(rechter_bereich).grid(row=5, column=0, sticky="ew", pady=15)

        ttk.Button(
            rechter_bereich,
            text="Getränke auffüllen",
            command=self.getraenke_auffuellen
        ).grid(row=6, column=0, sticky="ew", pady=4)

    def getraenk_auswaehlen(self, name, preis):
        self.ausgewaehltes_getraenk = {
            "name": name,
            "preis": preis
        }

        anzeigeInfo = [
            f"Ausgewählt: {name}",
            f"Preis: {preis:.2f} €",
            f"Eingeworfen: {self.eingeworfenes_geld:.2f} €"
            ]

        if self.eingeworfenes_geld < preis:
            nochZahlen = preis - self.eingeworfenes_geld
            anzeigeInfo.append(f"Noch zu zahlen: {nochZahlen:.2f} €")

        self.display_text.set("\n".join(anzeigeInfo))

    def geld_hinzufuegen(self):
        try:
            betrag = float(self.geld_eingabe.get())
            if betrag <= 0:
                self.display_text.set("Bitte einen positiven Betrag eingeben")
                return

            self.eingeworfenes_geld += betrag
            self.geld_eingabe.delete(0, tk.END)

            #Display aktualisieren - falls ein Getränk ausgewählt ist
            if self.ausgewaehltes_getraenk:
                name = self.ausgewaehltes_getraenk["name"]
                preis = self.ausgewaehltes_getraenk["preis"]

                anzeigeInfo = [
                    f"Ausgewählt: {name}",
                    f"Preis: {preis:.2f} €",
                    f"Eingeworfen: {self.eingeworfenes_geld:.2f} €"
                ]

                if self.eingeworfenes_geld < preis:
                    nochZahlen = preis - self.eingeworfenes_geld
                    anzeigeInfo.append(f"Noch zu zahlen: {nochZahlen:.2f} €")

                self.display_text.set("\n".join(anzeigeInfo))
                  
            else:
                self.display_text.set(
                    f"Eingeworfen: {self.eingeworfenes_geld:.2f} €\n"
                    "Bitte Getränk auswählen"
                )
        except ValueError:
            self.display_text.set(
                "Ungültige Eingabe! Bitte Zahl eingeben!"
            )

    def bezahlen(self):
        #Kein Getränk ausgewählt
        if not self.ausgewaehltes_getraenk:
            self.display_text.set("Bitte zuerst ein Getränk auswählen")
            return

        name = self.ausgewaehltes_getraenk["name"]
        preis = self.ausgewaehltes_getraenk["preis"]

        #Nicht genug Geld eingeworfen
        if self.eingeworfenes_geld < preis:
            nochZahlen = preis - self.eingeworfenes_geld
            self.display_text.set(
                f"Nicht genug Geld. Fehlender Betrag: {nochZahlen:.2f} €"
            )
            return

        #Bezahlen erfolgreich
        self.vorrat[name]-= 1
        rueckgeld = self.eingeworfenes_geld - preis

        #Bestand zurücksetzen
        self.ausgewaehltes_getraenk = None
        self.eingeworfenes_geld = 0.00

        #Ausgabe anzeigen
        if rueckgeld == 0:
            self.display_text.set(
                f"{name} wird ausgegeben!\n"
                "Vielen Dank für deinen Einkauf, bis bald!"
            )
        else:
            self.display_text.set(
                f"{name} wird ausgegeben\n"
                f"Rückgeld: {rueckgeld:.2f} €\n"
                "Vielen Dank für deinen Einkauf, bis bald!"
            )

        #Button aktualisieren
        self.aktu_button()

    def aktu_button(self):
        for name, button in self.getraenke_buttons.items():
            text = button.cget("text")
            zeilen = text.split("\n")

            if len(zeilen) >= 3:
                name_zeile = zeilen[0]
                preis_zeile = zeilen[1]
                anzahl_zeile = f"({self.vorrat[name]}x)"

                button.config(text=f"{name_zeile}\n{preis_zeile}\n{anzahl_zeile}")


    def abbrechen(self):

        #Rückgeld ausgeben
        rueckgeld = self.eingeworfenes_geld
        
        self.ausgewaehltes_getraenk = None
        self.eingeworfenes_geld = 0.00
        self.geld_eingabe.delete(0, tk.END)

        if rueckgeld > 0:
            self.display_text.set(
                f"Yio00oo here is {rueckgeld:.2f} € back To YAa pocket Bra ^^"
            )

        else:
            self.display_text.set(
            "Vorgang abbgebrochen\n\n"
            "Wähl ma was neues hihi :p"
            )


    def getraenke_auffuellen(self):
        pass


root = tk.Tk()
app = GetraenkeautomatApp(root)
root.mainloop()