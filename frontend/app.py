import tkinter as tk
from tkinter import ttk


class VendingMachineApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Getränkeautomat")
        self.geometry("850x600")
        self.minsize(700, 500)

        self.aspect(17, 12, 17, 12)

        self.configure(bg = "#f4f5f7")


        # Configure the main grid
        #Determine the weight of rows and columns
        self.grid_rowconfigure(0, weight = 0)
        self.grid_rowconfigure(1, weight = 5)
        self.grid_columnconfigure(0, weight = 1)

        self._setup_style()
        self._create_layout()

    def _setup_style(self):
        # configure styles for the complete app
        self.style = ttk.Style()
        self.style.theme_use("clam")

        # configure styles forspecific widgets
        self.style.configure("TFrame", background="#f4f5f7")
        self.style.configure("TLabel", font=("Helvetica", 18), background = "#e8ecff", foreground = "#16202b")
        self.style.configure("Header.TLabel", font=("Helvetica", 18, "bold"))
        self.style.configure("TButton", font=("Helvetica", 10, "bold"))
        self.style.configure("Action.TButton", background="#27ae60", foreground="white")


    def _create_layout(self):
        headerFrame = ttk.Frame(self, padding = 15)
        headerFrame.grid(column=0, row=0, sticky = "ew")
        headerFrame.grid_columnconfigure(0, weight = 1)

        titleLabel = ttk.Label(
            headerFrame,
            text = "Getränkeautomat",
            style = "Header.TLabel"
        )
        titleLabel.grid(row = 0, column = 0, sticky = "ew")

        # Frame to show and select drinks
        drinkFrame = ttk.Frame(self, padding = 15)
        drinkFrame.grid(column = 0, row = 1, sticky = "nsew")

        drinkFrame.grid_columnconfigure((0, 1), weight = 1, uniform = "drink_rows")
        drinkFrame.grid_rowconfigure((0, 1, 2), weight = 1, uniform = "drink_columns")

        # Frame to show and input money
        moneyFrame = ttk.Frame(self, padding = 15)
        moneyFrame.grid(column = 1, row = 1, sticky = "nsew")
        moneyFrame.grid_columnconfigure(0, weight = 1)
        moneyFrame.grid_rowconfigure(0, weight = 1)
        moneyFrame.grid_rowconfigure(1, weight = 5)


        #functions for drink buttons
        def button1_pressed():
            print("Cola ausgewählt")

        def button2_pressed():
            print("Getränk 2 ausgewählt")

        def button3_pressed():
            print("Getränk 3 ausgewählt")

        def button4_pressed():
            print("Getränk 4 ausgewählt")

        def button5_pressed():
            print("Getränk 5 ausgewählt")

        def button6_pressed():
            print("Getränk 6 ausgewählt")

        #Erstellen der Buttons für die Getränke
        drink1Button = ttk.Button(
            drinkFrame,
            text = "Cola\n1,50€",
            command = button1_pressed
        )
        drink1Button.grid(row = 0, column = 0, padx = 5, pady = 5, sticky = "nsew")

        drink2Button = ttk.Button(
            drinkFrame,
            text = "Fanta\n1,50€",
            command = button2_pressed
        )
        drink2Button.grid(row = 0, column = 1, padx = 5, pady = 5, sticky = "nsew")

        drink3Button = ttk.Button(
            drinkFrame,
            text = "3\n1,50€",
            command = button3_pressed
        )
        drink3Button.grid(row = 1, column = 0, padx = 5, pady = 5, sticky = "nsew")

        drink4Button = ttk.Button(
            drinkFrame,
            text = "4\n1,50€",
            command = button4_pressed
        )
        drink4Button.grid(row = 1, column = 1, padx = 5, pady = 5, sticky = "nsew")

        drink5Button = ttk.Button(
            drinkFrame,
            text = "5\n1,50€",
            command = button5_pressed
        )
        drink5Button.grid(row = 2, column = 0, padx = 5, pady = 5, sticky = "nsew")

        drink6Button = ttk.Button(
            drinkFrame,
            text = "6\n1,50€",
            command = button6_pressed 
        )
        drink6Button.grid(row = 2, column = 1, padx = 5, pady = 5, sticky = "nsew")

        #funcitons for buttons inside moneyFrame

        def tenCentButton_pressed():
            pass
        def twentyCentButton_pressed():
            pass
        def fiftyCentButton_pressed():
            pass
        def oneEuroButton_pressed():
            pass
        def twoEuroButton_pressed():
            pass
        

        # Display for current and total amount
        moneyInput = ttk.Label(
            moneyFrame,
            text = "test",
            style = "TLabel"
            )
        moneyInput.grid(row = 0, column = 0, padx = 5, pady = 5, sticky = "nsew")


        #Buttons for the input of money
        tenCentButton  =ttk.Button(
            moneyFrame,
            text = "10 Cent",
            command = tenCentButton_pressed
        )
        tenCentButton.grid(row = 1, column = 0, padx = 5, pady = 5, sticky = "nsew")


        twentyCentButton  =ttk.Button(
            moneyFrame,
            text = "20 Cent",
            command = twentyCentButton_pressed
        )
        twentyCentButton.grid(row = 1, column = 1, padx = 5, pady = 5, sticky = "nsew")


        fiftyCentButton  =ttk.Button(
            moneyFrame,
            text = "50 Cent",
            command = fiftyCentButton_pressed
        )
        fiftyCentButton.grid(row = 1, column = 2, padx = 5, pady = 5, sticky = "nsew")


        oneEuroButton  =ttk.Button(
            moneyFrame,
            text = "1 Euro",
            command = oneEuroButton_pressed
        )
        oneEuroButton.grid(row = 1, column = 3, padx = 5, pady = 5, sticky = "nsew")


        twoEuroButton  =ttk.Button(
            moneyFrame,
            text = "2 Euro",
            command = twoEuroButton_pressed
        )
        twoEuroButton.grid(row = 1, column = 4, padx = 5, pady = 5, sticky = "nsew")






if __name__ == "__main__":
    app = VendingMachineApp()
    app.mainloop()