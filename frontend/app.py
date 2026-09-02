import tkinter as tk
from tkinter import ttk, messagebox


class VendingMachineApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Getränkeautomat")
        self.geometry("850x600")
        self.minsize(700, 500)

        self.grid_rowconfigure(0, weight = 1)
        self.grid_rowconfigure(1, weight = 5)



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

        headerFrame.grid_columnconfigure(0, weight = 1)

        titleLabel = ttk.Label(
            headerFrame,
            text = "Getränkeautomat",
            style = "TLabel"
        )
        titleLabel.grid(row = 0, column = 0, sticky = "ew")

        # Frame um Getränke anzuzeigen/auszuwählen
        drinkFrame = ttk.Frame(self, padding = 15)
        drinkFrame.grid(column = 0, row = 1, sticky = "n")


        #Funktionen für Getränke Buttons
        def button1_pressed():
            print("button was pressed")

        def button2_pressed():
            pass

        #Erstellen der Buttons für die Getränke
        drink1Button = ttk.Button(
            drinkFrame,
            text = "Cola\n1,50€",
            command = button1_pressed
        )
        drink1Button.grid(row = 0, column = 0, padx = 5)

        drink2Button = ttk.Button(
            drinkFrame,
            text = "Fanta\n1,50€",
            command = button2_pressed
        )
        drink2Button.grid(row = 0, column = 1, padx = 5)

        drink2Button = ttk.Button(
            drinkFrame,
            text = "Fanta\n1,50€",
            command = button2_pressed
        )
        drink2Button.grid(row = 0, column = 1, padx = 5)


        # Buttons still to be altered!!!
        drink2Button = ttk.Button(
            drinkFrame,
            text = "Fanta\n1,50€",
            command = button2_pressed
        )
        drink2Button.grid(row = 0, column = 1, padx = 5)

        drink2Button = ttk.Button(
            drinkFrame,
            text = "Fanta\n1,50€",
            command = button2_pressed
        )
        drink2Button.grid(row = 0, column = 1, padx = 5)

        drink2Button = ttk.Button(
            drinkFrame,
            text = "Fanta\n1,50€",
            command = button2_pressed
        )
        drink2Button.grid(row = 0, column = 1, padx = 5)

        drink2Button = ttk.Button(
            drinkFrame,
            text = "Fanta\n1,50€",
            command = button2_pressed
        )
        drink2Button.grid(row = 0, column = 1, padx = 5)





if __name__ == "__main__":
    app = VendingMachineApp()
    app.mainloop()