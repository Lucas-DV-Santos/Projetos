import flet as ft
from Python.Projetos_Python.Flet.Aula7.custom_checkbox import Checkbox

def main(page: ft.Page):
    page.theme_mode = ft.ThemeMode.DARK
    page.title="Minhas Tarefas"
    page.window.width = 400
    page.window.height = 650    
    page.padding = ft.Padding.only(top=20, left=20, right=20, bottom=20)

    def add_task(e):
        print(new_task.value)
        task_list.controls.append(Checkbox(new_task.value))
        new_task.value=''
        page.update()
        
    new_task = ft.TextField(hint_text="Enter Your Task...", expand=True)
    new_button = ft.FloatingActionButton(
        icon=ft.Icons.ADD, 
        on_click=add_task
    )

    task_list = ft.Column()

    coluna1 = ft.Column(
        width=400,
        controls=[
            ft.Row(
                controls=[
                    new_task,
                    new_button
                ]
            ),
            task_list,
            
        ]
    )

    page.add(coluna1)

    
    

ft.run(main)