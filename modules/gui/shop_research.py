from modules.bot.shop_research.scrape_shopee import scrape_shopee
from modules.bot.shop_research.scrape_haiying import scrape_haiying
from modules.bot.shop_research.json_to_excel import json_to_excel
from modules.bot.shop_research.generate_images import generate_images
from modules.bot.shop_research.reset_json import reset_json
from CTkMessagebox import CTkMessagebox
import customtkinter
import threading


# SHOP RESEARCH
class shop_research():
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
                canvas=[self.running_bar, self.running_button, self.running_stop, progress]
                return canvas
            # EXECUTE
            if str(self.action_options_entry.get()).strip() == 'Scrape Shopee':
                if 'shopee.co.id' in str(self.scraping_target_entry.get()).lower():
                    datas=[self.scraping_target_entry.get(), self.stop]
                    threading.Thread(target=scrape_shopee, args=(set_canvas(), datas)).start()
                else:
                    CTkMessagebox(icon='warning', title='ERROR..!', message=f'Scrape toko (SHOPEE)')
            elif str(self.action_options_entry.get()).strip() == 'Scrape Haiying':
                if 'shopee.co.id' in str(self.scraping_target_entry.get()).lower():
                    datas=[self.scraping_target_entry.get(), self.stop]
                    threading.Thread(target=scrape_haiying, args=(set_canvas(), datas)).start()
                else:
                    CTkMessagebox(icon='warning', title='ERROR..!', message=f'Scrape toko (HAIYING)')
            elif str(self.action_options_entry.get()).strip() == 'Json to Excel':
                datas=[self.stop]
                threading.Thread(target=json_to_excel, args=(set_canvas(), datas)).start()
            elif str(self.action_options_entry.get()).strip() == 'Generate Images':
                datas=[self.stop]
                threading.Thread(target=generate_images, args=(set_canvas(), datas)).start()
            elif str(self.action_options_entry.get()).strip() == 'Reset Json':
                datas=[self.stop]
                threading.Thread(target=reset_json, args=(set_canvas(), datas)).start()
        # EVENT OPTIONS
        def event_options(choice):
            if str(choice).strip() in ['Scrape Shopee','Scrape Haiying']:
                self.scraping_target_label.grid()
                self.scraping_target_entry.grid()
            else:
                self.scraping_target_label.grid_remove()
                self.scraping_target_entry.grid_remove()
        # MAIN (FRAME)
        self.main_frame=customtkinter.CTkFrame(frame)
        self.main_frame.grid(column=0, row=0)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        # DATA (FRAME)
        self.data_frame=customtkinter.CTkFrame(self.main_frame, fg_color='transparent')
        self.data_frame.grid(column=0, row=0)
        self.data_frame.grid_columnconfigure(1, weight=1)
        self.data_frame.grid_rowconfigure(1, weight=1)
        # ACTION OPTIONS
        self.action_options_label=customtkinter.CTkButton(self.data_frame, corner_radius=0, height=24, width=140, text='  Action Options', state='disabled', text_color_disabled='gray100', fg_color='#939BA2', anchor='w')
        self.action_options_label.grid(column=0, row=0, padx=[30,0], pady=[30,10], sticky='nsew')
        self.action_options_entry=customtkinter.CTkComboBox(self.data_frame, corner_radius=0, height=24, width=600, values=[' Scrape Shopee',' Scrape Haiying',' Json to Excel',' Generate Images',' Reset Json'], command=event_options)
        self.action_options_entry.grid(column=1, row=0, padx=[0,30], pady=[30,10], sticky='nsew')
        # SCRAPING TARGET
        self.scraping_target_label=customtkinter.CTkButton(self.data_frame, corner_radius=0, height=24, width=140, text='  Scraping Target', state='disabled', text_color_disabled='gray100', fg_color='#939BA2', anchor='w')
        self.scraping_target_label.grid(column=0, row=1, padx=[30,0], pady=[5,10], sticky='nsew')
        self.scraping_target_entry=customtkinter.CTkEntry(self.data_frame, corner_radius=0, height=24, width=600, placeholder_text='masukkan link toko shopee')
        self.scraping_target_entry.grid(column=1, row=1, padx=[0,30], pady=[5,10], sticky='nsew')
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