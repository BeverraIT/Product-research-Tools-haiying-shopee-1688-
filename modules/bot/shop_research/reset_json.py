from CTkMessagebox import CTkMessagebox
import json


# RESET JSON
class reset_json():
    def __init__(self, canvas, datas):
        # NUMBER
        num=[]
        # EXTRACT (CANVAS)
        get_running_bar=canvas[0]
        get_running_button=canvas[1]
        get_running_stop=canvas[2]
        get_progress_entry=canvas[3]
        # EXTRACT (DATAS)
        get_stop=datas[0]
        # EXCECUTE
        with open('json/database.json','w') as file: file.write(json.dumps({}))
        # LOG PROGRESS
        num.append(0)
        get_progress_entry.insert('end', f'[ reset json ]   berhasil membersihkan data scraping\n')
        get_progress_entry.see('end')
        # LOG PROGRESS (DONE)
        if CTkMessagebox(icon='check', title='SUCCESSFUL..!', message=f'Reset json (CLEAR)'):
            get_running_bar.stop()
            get_running_bar.grid_remove()
            get_running_stop.grid_remove()
            get_running_button.grid()