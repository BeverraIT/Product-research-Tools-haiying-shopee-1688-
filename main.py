from modules.gui.shop_research import shop_research
from modules.gui.web1688_research import web1688_research
import customtkinter


''' *******************************************
Software    : Products Research Tools
Version     : 1.3
Release     : 18/12/2025
Author      : Ardi (Mr. Peye)
Company     : Haven Store (online shop)
******************************************* '''


version='V1.3'
release='18/12/2025'
width=850
height=550


# WELCOME (DASHBOARD)
def welcome():
    # EVENT TABVIEW
    def event_tabview():
        if str(tabview.get()).strip() == 'Shop Research':
            progress_1688_research.grid_remove()
            progress_shop_research.grid()
        elif str(tabview.get()).strip() == '1688 Research':
            progress_shop_research.grid_remove()
            progress_1688_research.grid()
    # APP THEME
    customtkinter.set_appearance_mode('light')
    customtkinter.set_default_color_theme('dark-blue')
    # APP CONFIGURE
    app=customtkinter.CTk()
    app.title(f'Products Research Tools {version} ({release})')
    x=(app.winfo_screenwidth()//2)-(width//2)
    y=(app.winfo_screenheight()//2)-(height//1.8)
    app.geometry('{}x{}+{}+{}'.format(width, height, x, y))
    app.resizable(False, False)
    # GRID LAYOUT (1x2)
    app.grid_columnconfigure(0, weight=1)
    app.grid_rowconfigure(2, weight=1)
    # TITLE (FRAME)
    title_frame=customtkinter.CTkFrame(app, height=50, fg_color='transparent')
    title_frame.grid(column=0, row=0, padx=0, pady=[25,15], sticky='nsew')
    title_frame.grid_columnconfigure(0, weight=1)
    title_frame.grid_rowconfigure(0, weight=1)
    # TITLE
    title_label=customtkinter.CTkLabel(title_frame, text='Products Research Tools', font=('Arial', 24))
    title_label.grid(column=0, row=0, padx=0, pady=0, sticky='nsew')
    # CONTENTS (FRAME)
    contents_frame=customtkinter.CTkFrame(app, fg_color='transparent')
    contents_frame.grid(column=0, row=1, padx=0, pady=[0,10])
    contents_frame.grid_columnconfigure(0, weight=1)
    contents_frame.grid_rowconfigure(1, weight=1)
    # TABVIEW
    tabview=customtkinter.CTkTabview(contents_frame, height=0, command=event_tabview)
    tabview.grid(column=0, row=0, padx=20, pady=0)
    tabview.add(' Shop Research ')
    tabview.add(' 1688 Research ')
    # SHOP RESEARCH (PROGRESS)
    progress_shop_research=customtkinter.CTkTextbox(app, border_width=2)
    progress_shop_research.grid(column=0, row=2, padx=20, pady=[10,20], sticky='nsew')
    # 1688 RESEARCH (PROGRESS)
    progress_1688_research=customtkinter.CTkTextbox(app, border_width=2)
    progress_1688_research.grid(column=0, row=2, padx=20, pady=[10,20], sticky='nsew')
    progress_1688_research.grid_remove()
    # SHOP RESEARCH (DASHBOARD)
    shop_research(frame=tabview.tab(' Shop Research '), progress=progress_shop_research)
    # 1688 RESEARCH (DASHBOARD)
    web1688_research(frame=tabview.tab(' 1688 Research '), progress=progress_1688_research)
    # MAINLOOP
    app.mainloop()


# RUNNING
if __name__ == '__main__': welcome()