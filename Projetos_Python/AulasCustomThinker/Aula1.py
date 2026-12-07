
import customtkinter as ctk

janela = ctk.CTk()

janela._set_appearance_mode("dark")

btn = ctk.CTkButton(
    janela,
    text="Click me",
    fg_color="#2E8B57",          
    border_color="#A3E4D7",      
    border_width=2,
)

btn.pack()




janela.mainloop()

