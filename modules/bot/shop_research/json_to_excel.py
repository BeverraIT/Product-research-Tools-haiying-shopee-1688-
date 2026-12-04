from CTkMessagebox import CTkMessagebox
import xlwings
import json


# JSON TO EXCEL
class json_to_excel():
    def __init__(self, canvas, datas):
        # RUNNING
        with xlwings.App(visible=False) as app:
            # EXTRACT (CANVAS)
            get_running_bar=canvas[0]
            get_running_button=canvas[1]
            get_running_stop=canvas[2]
            get_progress_entry=canvas[3]
            # EXTRACT (DATAS)
            get_stop=datas[0]
            # WORKBOOK
            workbook=app.books.open('Competitors Report.xlsx')
            # DATABASE
            database=json.loads(open(f'json/database.json','r').read())
            # GENERATING (TOTAL)
            def total_generating(**kwargs):
                # NUMBER
                num=[]
                # EXTRACT
                shop=kwargs['shop']
                # TEMPLATE
                template=workbook.sheets['TEMPLATE']
                # WORKSHEET
                try:
                    workbook.sheets[f'{shop}_total'].delete()
                except:
                    pass
                worksheet=workbook.sheets.add(name=f'{shop}_total', after=workbook.sheets[-1])
                template.cells.copy(worksheet.range('A1'))
                # CONTENTES
                contents=[]
                # GENERATE
                for link in database[shop]:
                    try:
                        # ROW
                        row=len(contents)+4
                        # EXTRACT
                        try:
                            get_image1=database[shop][link]['shopee']['image_1']
                            get_image2=database[shop][link]['shopee']['image_2']
                            get_image3=database[shop][link]['shopee']['image_3']
                            get_shop=database[shop][link]['shopee']['shop']
                            get_price=database[shop][link]['shopee']['price']
                        except:
                            get_image1=database[shop][link]['haiying']['image_1']
                            get_image2=database[shop][link]['haiying']['image_2']
                            get_image3=database[shop][link]['haiying']['image_3']
                            get_shop=database[shop][link]['haiying']['shop']
                            get_price=database[shop][link]['haiying']['price']
                        try:
                            get_quantity1=database[shop][link]['shopee']['quantity']
                            get_amount1=database[shop][link]['shopee']['amount']
                            get_omset1=database[shop][link]['shopee']['omset']
                        except:
                            get_quantity1=False
                            get_amount1=False
                            get_omset1=False
                        try:
                            get_quantity2=database[shop][link]['haiying']['quantity']
                            get_amount2=database[shop][link]['haiying']['amount']
                            get_omset2=database[shop][link]['haiying']['omset']
                        except:
                            get_quantity2=False
                            get_amount2=False
                            get_omset2=False
                        # DATA (CONTENTS-1)
                        a=link; b=get_image1; c=get_image2; d=get_image3; e=get_shop; f=get_price; g=get_quantity1; h=get_amount1; i=None; j=None
                        # DATA (CONTENTS-2)
                        k=get_quantity2; l=get_amount2; m=get_omset2
                        n=f'= IFERROR(IF(INT(J{row})>INT(F{row}+(F{row}*20%)),"Data Tidak Benar",""),"")'
                        o=f'= IFERROR(IF(M{row}="Data Tidak Benar",K{row},""),"")'
                        # APPEND (DATA)
                        contents.append([a, b, c, d, e, f, g, h, i, j, k, l, m, n, o])
                        # LOG PROGRESS
                        num.append(0)
                        get_progress_entry.insert('end', f'[ shop research ]  [ json to excel ]  [ {shop} ]  [ total ]   [ {len(num)} ]   {link}\n')
                        get_progress_entry.see('end')
                        # STOP HANDLING
                        if len(get_stop) != 0: break
                    except:
                        break
                # WRITE (WORKBOOK) =>> contents
                worksheet.range('A4').value=contents
                # SAVE (WORKBOOK)
                workbook.save()
                # SORT TOTAL KUANTITI (Z-A)
                data_range=worksheet.range(f'A4:O{len(contents)+3}')
                data_range.api.Sort(Key1=worksheet.range(f'G4:G{len(contents)+3}').api, Order1=2, Orientation=1, Header=0)
                # WRITE (WORKBOOK) =>> omset shopee
                worksheet.range('I4').value=f'= SUM(H4:H{len(contents)+3})'
                worksheet.range('I4').api.Font.Bold=True
                worksheet.range('I4').api.Font.Size=12
                # WRITE (WORKBOOK) =>> omset haiying (corrected)
                worksheet.range('P4').value=f'= MAX(M4:M{len(contents)+3})-SUM(O4:O{len(contents)+3})'
                worksheet.range('P4').api.Font.Bold=True
                worksheet.range('P4').api.Font.Size=12
                # SAVE (WORKBOOK)
                workbook.save()
            # GENERATING (TOP 50)
            def top50_generating(**kwargs):
                # NUMBER
                num=[]
                # EXTRACT
                shop=kwargs['shop']
                # TEMPLATE
                template=workbook.sheets['TEMPLATE']
                # WORKSHEET
                try:
                    workbook.sheets[f'{shop}_top 50'].delete()
                except:
                    pass
                worksheet=workbook.sheets.add(name=f'{shop}_top 50', after=workbook.sheets[-1])
                template.cells.copy(worksheet.range('A1'))
                # CONTENTES
                contents=[]
                # GENERATE
                for link in database[shop]:
                    try:
                        # ROW
                        row=len(contents)+4
                        # EXTRACT
                        try:
                            get_image1=database[shop][link]['shopee']['image_1'] + '_tn'
                            get_image2=database[shop][link]['shopee']['image_2'] + '_tn'
                            get_image3=database[shop][link]['shopee']['image_3'] + '_tn'
                            get_shop=database[shop][link]['shopee']['shop']
                            get_price=database[shop][link]['shopee']['price']
                        except:
                            get_image1=database[shop][link]['haiying']['image_1'] + '_tn'
                            get_image2=database[shop][link]['haiying']['image_2'] + '_tn'
                            get_image3=database[shop][link]['haiying']['image_3'] + '_tn'
                            get_shop=database[shop][link]['haiying']['shop']
                            get_price=database[shop][link]['haiying']['price']
                        try:
                            get_quantity1=database[shop][link]['shopee']['quantity']
                            get_amount1=database[shop][link]['shopee']['amount']
                            get_omset1=database[shop][link]['shopee']['omset']
                        except:
                            get_quantity1=False
                            get_amount1=0
                            get_omset1=False
                        try:
                            get_quantity2=database[shop][link]['haiying']['quantity']
                            get_amount2=database[shop][link]['haiying']['amount']
                            get_omset2=database[shop][link]['haiying']['omset']
                        except:
                            get_quantity2=False
                            get_amount2=0
                            get_omset2=False
                        # DATA (CONTENTS-1)
                        a=f'=HYPERLINK("{link}","{link}")'; b=str(get_image1).replace('null_tn','BLANK'); c=str(get_image2).replace('null_tn','BLANK'); d=str(get_image3).replace('null_tn','BLANK'); e=get_shop; f=get_price; g=get_quantity1; h=get_amount1; i=None; j=None
                        # DATA (CONTENTS-2)
                        k=get_quantity2; l=get_amount2; m=get_omset2
                        n=f'= IFERROR(IF(INT(J{row})>INT(F{row}+(F{row}*20%)),"Data Tidak Benar",""),"")'
                        o=f'= IFERROR(IF(M{row}="Data Tidak Benar",K{row},""),"")'
                        # APPEND (DATA)
                        contents.append([a, b, c, d, e, f, g, h, i, j, k, l,m, n, o])
                        # LOG PROGRESS
                        num.append(0)
                        get_progress_entry.insert('end', f'[ shop research ]  [ json to excel ]  [ {shop} ]  [ top 50 ]   [ {len(num)} ]   {link}\n')
                        get_progress_entry.see('end')
                        # STOP HANDLING
                        if len(get_stop) != 0: break
                    except:
                        break
                # WRITE (WORKBOOK) =>> contents
                worksheet.range('A4').value=contents
                # SAVE (WORKBOOK)
                workbook.save()
                # SORT TOTAL PENJUALAN (Z-A)
                data_range=worksheet.range(f'A4:O{len(contents)+3}')
                data_range.api.Sort(Key1=worksheet.range(f'H4:H{len(contents)+3}').api, Order1=2, Orientation=1, Header=0)
                # WRITE (WORKBOOK) =>> omset shopee
                worksheet.range('I4').value=f'= {shop}_total!I4'
                worksheet.range('I4').api.Font.Bold=True
                worksheet.range('I4').api.Font.Size=12
                # WRITE (WORKBOOK) =>> omset haiying (corrected)
                worksheet.range('P4').value=f'= {shop}_total!P4'
                worksheet.range('P4').api.Font.Bold=True
                worksheet.range('P4').api.Font.Size=12
                # CLEAR (CONTENTS)
                worksheet.range(f'54:{len(contents)+3}').clear_contents()
                # HIDDEN (COLUMNS)
                worksheet.range('M:O').api.EntireColumn.Hidden = True
                # SAVE (WORKBOOK)
                workbook.save()
            # RUNNING
            for shop in database:
                if len(get_stop) == 0: total_generating(shop=shop)
                if len(get_stop) == 0: top50_generating(shop=shop)
        # LOG PROGRESS (DONE)
        if CTkMessagebox(icon='check', title='SUCCESSFUL..!', message=f'Json to excel (GENERATE)'):
            get_running_bar.stop()
            get_running_bar.grid_remove()
            get_running_stop.grid_remove()
            get_running_button.grid()