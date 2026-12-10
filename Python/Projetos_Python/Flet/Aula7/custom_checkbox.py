import flet as ft

class Checkbox(ft.Row):
    def __init__(self, text):
        super().__init__()
        self.text_view = ft.Text(text)
        self.text_edit = ft.TextField(text, visible=False)
        self.edit_button = ft.IconButton(ft.Icons.EDIT, on_click=self.edit)
        self.save_button = ft.IconButton(ft.Icons.CHECK, on_click=self.save, visible=False)
        self.delete_button = ft.IconButton(ft.Icons.DELETE, on_click=self.delete)
        

        self.controls = [
            ft.Checkbox(),
            self.text_view,
            self.text_edit,
            self.edit_button,
            self.save_button,
            self.delete_button
        ]

    def edit(self, e):
        self.edit_button.visible = False
        self.delete_button.visible = False
        self.text_view.visible = False
        self.text_edit.visible = True
        self.save_button.visible = True
        self.update()

    def save(self, e):
        self.edit_button.visible = True
        self.delete_button.visible = True
        self.text_view.visible = True
        self.text_edit.visible = False
        self.save_button.visible = False
        self.text_view.value = self.text_edit.value
        self.update()

    def delete(self, e):
        self.visible = False
        self.update()
     
    def alarm(self, e):
        pass