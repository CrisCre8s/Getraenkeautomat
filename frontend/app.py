import tkinter as tk
from tkinter import ttk, messagebox


class VendingMachineApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Getränkeautomat")
        self.geometry("850x600")
        self.minsize(700, 500)

        self.grid_rowconfigure(0, weight = 1)
        self.grid_rowconfigure(1, weight = 1)



        self._setup_style()
        self._create_layout()

    def _setup_style(self):
        # configure styles for the complete app
        self.style = ttk.Style()
        self.style.theme_use("clam")

        # configure styles forspecific widgets 
        self.style.configure("TFrame", background="#f4f5f7")
        self.style.configure("TLabel", background="#f4f5f76")
        self.style.configure("Header.TLabel", font=("Helvetica", 18, "bold"), foreground="#2c3e50")
        self.style.configure("TButton", font=("Helvetica", 10, "bold"))
        self.style.configure("Action.TButton", background="#27ae60", foreground="white")


    def _create_layout(self):
        headerFrame = ttk.Frame(self, padding = 15)
        headerFrame.grid(column=0, row=1)

        titleLabel = ttk.Label(
            headerFrame,
            text = "Getränkeautomat",
            style = "TFrame"
        )
        titleLabel.pack(side = "left")

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(expand = "true", padx = 15, pady = (0, 15))

        self.customerFrame = (ttk.Frame(self.notebook, padding = 15))
        self.notebook.add(self.customerFrame, text = "Kundensicht")

        self.technicianFrame = (ttk.Frame(self.notebook, padding = 15))
        self.notebook.add(self.technicianFrame, text = "Technikersicht")

        self.drinkFrame = (ttk.Frame(self.notebook, padding = 15))
        self.notebook.add(self.drinkFrame, text = "Getränkeauswahl")


        self._buildCustomerView()
        self._buildTechnicianView()
        

    def _buildCustomerView(self):
        lbl = ttk.Label(
            self.customerFrame,
            text = "Bitte wählen Sie ein Getränk aus",
            font = ("Helvetica", 12, "italic")
        )
        lbl.pack(anchor="w", pady=(0, 15))

        #Platzhalter zum testen
        drinks_grid = ttk.Frame(self.customerFrame)
        drinks_grid.pack(fill="both", expand=True)



        sample_lbl = ttk.Label(
            self.drinkFrame,
            text = "Welches Getränk möchten Sie?",
            font = ("Helvetica", 12, "italic")
        )
        sample_lbl.pack(anchor="w", pady=(0, 15))
        # Beispiel-Button zum Testen
        sample_btn = ttk.Button(
            drinks_grid, 
            text="Cola (1.50 €)", 
            command=lambda: messagebox.showinfo("Auswahl", "Cola gewählt!")
    )
        sample_btn.grid(row=0, column=0, padx=10, pady=10, ipady=10)



            

    def _buildTechnicianView(self):
        lbl = ttk.Label(
            self.technicianFrame,
            text = "Technikeranzeige",
            font=("Helvetica", 12, "bold")
        )




if __name__ == "__main__":
    app = VendingMachineApp()
    app.mainloop()