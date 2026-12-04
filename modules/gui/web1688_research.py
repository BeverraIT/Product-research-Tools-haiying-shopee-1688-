from modules.bot.web1688_research.scrape_products import scrape_products
from modules.bot.web1688_research.sort_by_modal import sort_by_modal
from modules.bot.web1688_research.scrape_50_link import scrape_50_link
from CTkMessagebox import CTkMessagebox
import customtkinter
import threading
import tkinter.filedialog


# 1688 RESEARCH
class web1688_research():
    def __init__(self, frame, progress):
        # STOP
        self.stop=[]
        def stop(): self.stop.append(0)
        # RUNNING
        def running():
            # SET CANVAS
            def set_canvas():
                if 0 in self.stop: self.stop.remove(0)
                self.running_button.grid_remove()
                self.running_bar.grid()
                self.running_bar.start()
                self.running_stop.grid()
                canvas=[self.running_bar, self.running_button,  self.running_stop, progress]
                return canvas
            # EXECUTE
            if str(self.action_options_entry.get()).strip() == 'Scrape Products':
                import os
                images_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','bot','web1688_research','images')
                valid_imgs=[f for f in os.listdir(images_folder) if f.lower().endswith(('.jpg','.jpeg','.png','.bmp','.webp'))] if os.path.isdir(images_folder) else []
                if len(valid_imgs) > 0:
                    datas=['','','',self.stop]
                    threading.Thread(target=scrape_products, args=(set_canvas(), datas)).start()
                else:
                    CTkMessagebox(icon='warning', title='ERROR..!', message='Belum ada gambar!\nPilih folder gambar terlebih dahulu.')
            elif str(self.action_options_entry.get()).strip() == 'Scrape 50 Link':
                if len(self.excel_50link_path) != 0:
                    datas=[self.excel_50link_path, self.stop]
                    threading.Thread(target=scrape_50_link, args=(set_canvas(), datas)).start()
                else:
                    CTkMessagebox(icon='warning', title='ERROR..!', message='Pilih file Excel terlebih dahulu!')
            elif str(self.action_options_entry.get()).strip() == 'Sort by Modal':
                if (len(self.excel_filename_entry.get()) != 0) and (len(self.modal_limit_entry.get()) != 0) and (len(self.modal_extra_entry.get()) != 0):
                    datas=[self.excel_filename_entry.get(), self.modal_limit_entry.get(), self.modal_extra_entry.get(), self.stop]
                    threading.Thread(target=sort_by_modal, args=(set_canvas(), datas)).start()
                else:
                    CTkMessagebox(icon='warning', title='ERROR..!', message=f'Sort by modal (1688.COM)')
        # EVENT OPTIONS
        def event_options(choice):
            self.search_image_label.grid_remove()
            self.search_image_button.grid_remove()
            self.search_image_info.grid_remove()
            self.excel_50link_label.grid_remove()
            self.excel_50link_button.grid_remove()
            self.excel_50link_info.grid_remove()
            self.excel_filename_label.grid_remove()
            self.excel_filename_entry.grid_remove()
            self.modal_limit_label.grid_remove()
            self.modal_limit_entry.grid_remove()
            self.modal_extra_label.grid_remove()
            self.modal_extra_entry.grid_remove()
            if str(choice).strip() in ['Scrape 50 Link']:
                self.excel_50link_label.grid()
                self.excel_50link_button.grid()
                self.excel_50link_info.grid()
            elif str(choice).strip() in ['Scrape Products']:
                self.search_image_label.grid()
                self.search_image_button.grid()
                self.search_image_info.grid()
            elif str(choice).strip() in ['Sort by Modal']:
                self.excel_filename_label.grid()
                self.excel_filename_entry.grid()
                self.modal_limit_label.grid()
                self.modal_limit_entry.grid()
                self.modal_extra_label.grid()
                self.modal_extra_entry.grid()
        # MAIN (FRAME)
        self.main_frame=customtkinter.CTkFrame(frame)
        self.main_frame.grid(column=0, row=0)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        # DATA (FRAME)
        self.data_frame=customtkinter.CTkFrame(self.main_frame, fg_color='transparent')
        self.data_frame.grid(column=0, row=0)
        self.data_frame.grid_columnconfigure(1, weight=1)
        self.data_frame.grid_rowconfigure(6, weight=1)
        # ACTION OPTIONS
        self.action_options_label=customtkinter.CTkButton(self.data_frame, corner_radius=0, height=24, width=140, text='  Action Options', state='disabled', text_color_disabled='gray100', fg_color='#939BA2', anchor='w')
        self.action_options_label.grid(column=0, row=0, padx=[30,0], pady=[30,10], sticky='nsew')
        self.action_options_entry=customtkinter.CTkComboBox(self.data_frame, corner_radius=0, height=24, width=600, values=[' Scrape Products',' Scrape 50 Link',' Sort by Modal'], command=event_options)
        self.action_options_entry.grid(column=1, row=0, padx=[0,30], pady=[30,10], sticky='nsew')
        # SEARCH IMAGE (BROWSE FOLDER)
        self.search_image_folder=''
        def browse_image_folder():
            import os, shutil
            files=tkinter.filedialog.askopenfilenames(
                title='Pilih Gambar (max 3 file)',
                filetypes=[('Image Files','*.jpg *.jpeg *.png *.bmp *.webp')]
            )
            if files:
                selected=list(files)[:3]
                short_names=[f.split('/')[-1].split('\\')[-1][:20] for f in selected]
                names=', '.join(short_names)
                self.search_image_info.configure(text=f'  {len(selected)} gambar dipilih: {names}')
                # Copy ke images folder di script
                valid_ext=('.jpg','.jpeg','.png','.bmp','.webp')
                images_target=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','bot','web1688_research','images')
                os.makedirs(images_target, exist_ok=True)
                # Hapus file lama
                for f in os.listdir(images_target):
                    if f.lower().endswith(valid_ext): os.remove(os.path.join(images_target,f))
                # Copy file baru
                for f in selected:
                    shutil.copy2(f, os.path.join(images_target, f.split('/')[-1].split('\\')[-1]))
        self.search_image_label=customtkinter.CTkButton(self.data_frame, corner_radius=0, height=24, width=140, text='  Search Image', state='disabled', text_color_disabled='gray100', fg_color='#939BA2', anchor='w')
        self.search_image_label.grid(column=0, row=1, padx=[30,0], pady=[5,10], sticky='nsew')
        self.search_image_button=customtkinter.CTkButton(self.data_frame, corner_radius=0, height=24, width=600, text='📂  Browse Folder Gambar (max 3 file)', command=browse_image_folder, fg_color='#4A90D9', hover_color='#357ABD', anchor='w')
        self.search_image_button.grid(column=1, row=1, padx=[0,30], pady=[5,10], sticky='nsew')
        self.search_image_info=customtkinter.CTkLabel(self.data_frame, corner_radius=0, height=24, width=600, text='  Belum ada folder dipilih', text_color='gray50', anchor='w')
        self.search_image_info.grid(column=1, row=2, padx=[0,30], pady=[0,10], sticky='nsew')
        self.search_image_label.grid_remove()
        self.search_image_button.grid_remove()
        self.search_image_info.grid_remove()
        # EXCEL 50 LINK
        self.excel_50link_path=''
        def browse_excel_50link():
            path=tkinter.filedialog.askopenfilename(
                title='Pilih File Excel',
                filetypes=[('Excel Files','*.xlsx *.xls')]
            )
            if path:
                self.excel_50link_path=path
                fname=path.split('/')[-1].split('\\')[-1]
                self.excel_50link_info.configure(text=f'  {fname}')
        self.excel_50link_label=customtkinter.CTkButton(self.data_frame, corner_radius=0, height=24, width=140, text='  File Excel', state='disabled', text_color_disabled='gray100', fg_color='#939BA2', anchor='w')
        self.excel_50link_label.grid(column=0, row=2, padx=[30,0], pady=[5,10], sticky='nsew')
        self.excel_50link_button=customtkinter.CTkButton(self.data_frame, corner_radius=0, height=24, width=600, text='📂  Browse File Excel (.xlsx)', command=browse_excel_50link, fg_color='#4A90D9', hover_color='#357ABD', anchor='w')
        self.excel_50link_button.grid(column=1, row=2, padx=[0,30], pady=[5,10], sticky='nsew')
        self.excel_50link_info=customtkinter.CTkLabel(self.data_frame, corner_radius=0, height=24, width=600, text='  Belum ada file dipilih', text_color='gray50', anchor='w')
        self.excel_50link_info.grid(column=1, row=3, padx=[0,30], pady=[0,10], sticky='nsew')
        self.excel_50link_label.grid_remove()
        self.excel_50link_button.grid_remove()
        self.excel_50link_info.grid_remove()
        # EXCEL FILENAME
        self.excel_filename_label=customtkinter.CTkButton(self.data_frame, corner_radius=0, height=24, width=140, text='  Excel Filename', state='disabled', text_color_disabled='gray100', fg_color='#939BA2', anchor='w')
        self.excel_filename_label.grid(column=0, row=4, padx=[30,0], pady=[5,10], sticky='nsew')
        self.excel_filename_entry=customtkinter.CTkEntry(self.data_frame, corner_radius=0, height=24, width=600, placeholder_text='masukkan nama penyimpanan file')
        self.excel_filename_entry.grid(column=1, row=4, padx=[0,30], pady=[5,10], sticky='nsew')
        self.excel_filename_label.grid_remove()
        self.excel_filename_entry.grid_remove()
        # MODAL LIMIT
        self.modal_limit_label=customtkinter.CTkButton(self.data_frame, corner_radius=0, height=24, width=140, text='  Modal Limit (Rp)', state='disabled', text_color_disabled='gray100', fg_color='#939BA2', anchor='w')
        self.modal_limit_label.grid(column=0, row=5, padx=[30,0], pady=[5,10], sticky='nsew')
        self.modal_limit_entry=customtkinter.CTkEntry(self.data_frame, corner_radius=0, height=24, width=600, placeholder_text='masukkan harga kompetitor termurah')
        self.modal_limit_entry.grid(column=1, row=5, padx=[0,30], pady=[5,10], sticky='nsew')
        self.modal_limit_label.grid_remove()
        self.modal_limit_entry.grid_remove()
        # MODAL EXTRA
        self.modal_extra_label=customtkinter.CTkButton(self.data_frame, corner_radius=0, height=24, width=140, text='  Modal Extra (%)', state='disabled', text_color_disabled='gray100', fg_color='#939BA2', anchor='w')
        self.modal_extra_label.grid(column=0, row=6, padx=[30,0], pady=[5,10], sticky='nsew')
        self.modal_extra_entry=customtkinter.CTkEntry(self.data_frame, corner_radius=0, height=24, width=600, placeholder_text='masukkan presentase ekstra modal')
        self.modal_extra_entry.grid(column=1, row=6, padx=[0,30], pady=[5,10], sticky='nsew')
        self.modal_extra_entry.insert(0,"0")
        self.modal_extra_label.grid_remove()
        self.modal_extra_entry.grid_remove()
        # RUNNING (FRAME)
        self.running_frame=customtkinter.CTkFrame(self.main_frame, width=740, height=40, fg_color='gray85')
        self.running_frame.grid(column=0, row=1, padx=30, pady=20)
        self.running_frame.grid_columnconfigure(0, weight=1)
        self.running_frame.grid_rowconfigure(0, weight=1)
        # RUNNING BAR
        self.running_bar=customtkinter.CTkProgressBar(self.main_frame, progress_color='green', bg_color='gray85', fg_color='gray85', width=720, height=16, mode='determinate')
        self.running_bar.grid(column=0, row=1, padx=30, pady=20)
        self.running_bar.grid_remove()
        # RUNNING STOP
        self.running_stop=customtkinter.CTkButton(self.main_frame, width=100, height=40, text='STOP', command=stop)
        self.running_stop.grid(column=0, row=2, padx=30, pady=[5,15])
        self.running_stop.grid_remove()
        # RUNNING BUTTON
        self.running_button=customtkinter.CTkButton(self.running_frame, width=740, height=40, text='RUNNING NOW', command=running)
        self.running_button.grid(column=0, row=1)
        # HAPUS LOG BUTTON
        def clear_log(): progress.delete('1.0', 'end')
        self.clear_log_button=customtkinter.CTkButton(self.main_frame, width=120, height=28, text='Hapus Log', fg_color='gray60', hover_color='gray40', command=clear_log)
        self.clear_log_button.grid(column=0, row=3, padx=30, pady=[0,10], sticky='e')
