from CTkMessagebox import CTkMessagebox
import requests
import xlwings
import os


# GENERATE IMAGES
class generate_images():
    def __init__(self, canvas, datas):
        # RUNNING
        with xlwings.App(visible=False) as app:
            # NUMBER
            num=[]
            # EXTRACT (CANVAS)
            get_running_bar=canvas[0]
            get_running_button=canvas[1]
            get_running_stop=canvas[2]
            get_progress_entry=canvas[3]
            # EXTRACT (DATAS)
            get_stop=datas[0]
            # WORKBOOK
            workbook=app.books.open('Competitors Report.xlsx')
            # MAKEDIRS (_temp)
            try:
                os.makedirs('_temp')
            except:
                pass
            # RUNNING
            for sheet in workbook.sheet_names:
                if '_top 50' in str(sheet):
                    worksheet=workbook.sheets[sheet]
                    max_row=worksheet.used_range.last_cell.row
                    # SET WRAP TEXT
                    worksheet.range(f'B:D').wrap_text=True
                    # SET WIDTH & HEIGHT (CELLS)
                    worksheet.range('B:D').column_width=13
                    worksheet.range(f'4:{max_row}').row_height=72
                    # EXECUTE
                    for item in worksheet.range(f'A4:D{max_row}').value:
                        try:
                            # EXTRACT
                            get_product_url=item[0]
                            get_image1=item[1]
                            get_image2=item[2]
                            get_image3=item[3]
                            # GENERATE IMAGE (1)
                            with open(file='_temp/img_tempory.png', mode='wb') as file: file.write(requests.get(url=f'{get_image1}').content)
                            img_filepath=os.path.abspath('_temp/img_tempory.png')
                            worksheet.pictures.add(image=img_filepath, left=worksheet.range(f'B{num.count(sheet)+4}').left+1, top=worksheet.range(f'B{num.count(sheet)+4}').top+1, width=70, height=70)
                            os.remove(path=img_filepath)
                            # GENERATE IMAGE (2)
                            if get_image2 != 'BLANK':
                                with open(file='_temp/img_tempory.png', mode='wb') as file: file.write(requests.get(url=f'{get_image2}').content)
                                img_filepath=os.path.abspath('_temp/img_tempory.png')
                                worksheet.pictures.add(image=img_filepath, left=worksheet.range(f'C{num.count(sheet)+4}').left+1, top=worksheet.range(f'C{num.count(sheet)+4}').top+1, width=70, height=70)
                                os.remove(path=img_filepath)
                            # GENERATE IMAGE (3)
                            if get_image3 != 'BLANK':
                                with open(file='_temp/img_tempory.png', mode='wb') as file: file.write(requests.get(url=f'{get_image3}').content)
                                img_filepath=os.path.abspath('_temp/img_tempory.png')
                                worksheet.pictures.add(image=img_filepath, left=worksheet.range(f'D{num.count(sheet)+4}').left+1, top=worksheet.range(f'D{num.count(sheet)+4}').top+1, width=70, height=70)
                                os.remove(path=img_filepath)
                            # LOG PROGRESS
                            num.append(sheet)
                            get_progress_entry.insert('end', f'[ shop research ]  [ generate images ]  [ {sheet} ]   [ {num.count(sheet)} ]   {get_product_url}\n')
                            get_progress_entry.see('end')
                            # STOP HANDLING
                            if len(get_stop) != 0: break
                        except:
                            break
                    # SAVE WORKBOOK
                    workbook.save()
        # LOG PROGRESS (DONE)
        if CTkMessagebox(icon='check', title='SUCCESSFUL..!', message=f'Generate Images (DOWNLOAD)'):
            get_running_bar.stop()
            get_running_bar.grid_remove()
            get_running_stop.grid_remove()
            get_running_button.grid()