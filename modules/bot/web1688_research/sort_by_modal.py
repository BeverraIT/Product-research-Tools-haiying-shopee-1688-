from CTkMessagebox import CTkMessagebox
import requests
import xlwings


# SORT BY MODAL
class sort_by_modal():
    def __init__(self, canvas, datas):
        with xlwings.App(visible=False) as app:
            # IDR TO RMB
            def idr_to_rmb(value):
                # LOG PROGRESS
                get_progress_entry.insert('end', f'[ 1688 research ]  [ sort by modal ]  [ 0 ]   Convert IDR to RMB\n')
                get_progress_entry.see('end')
                # EXECUTE
                payload={"inputs":[{"format":"PLAINTEXT","value":value}],"calculationConfig":{"calculationType":"NUMERIC"},"unitConversion":{"category":"currency","sourceUnit":"idr","targetUnit":"cny"},"resultFormatSettings":{"decimalFormatType":0,"fixPrecision":12,"thousandSeparatorChar":" ","thousandthSeparatorChar":" "}}
                response=requests.post(url='https://mathda.com/api/v1/calculator/converter/convert', json=payload)
                convertion=float(response.json()['formattedTargetValue'])
                return convertion
            # EXTRACT (CANVAS)
            get_running_bar=canvas[0]
            get_running_button=canvas[1]
            get_running_stop=canvas[2]
            get_progress_entry=canvas[3]
            # EXTRACT (DATAS)
            get_excel_filename=str(datas[0]).strip().title()
            get_modal_limit=int(str(datas[1]).strip().replace('Rp','').replace('.',''))*0.5
            get_modal_extra=int(str(datas[2]).strip().replace('%',''))*get_modal_limit*0.01
            get_stop=datas[3]
            # SETTING (DATAS)
            set_modal_limit=idr_to_rmb(value=get_modal_limit+get_modal_extra)
            # WORKBOOK
            workbook=app.books.open('1688 Results.xlsx')
            worksheet=workbook.sheets['DATA']
            max_row=worksheet.used_range.last_cell.row
            # SCRAPING
            def scraping():
                database=[]
                for item in worksheet.range(f'A3:P{max_row}').value:
                    try:
                        get_link=str(item[6])
                        get_price=float(item[7])
                        if get_price <= set_modal_limit:
                            item[0]='=ROW()-2'; database.append(item)
                            # LOG PROGRESS
                            get_progress_entry.insert('end', f'[ 1688 research ]  [ sort by modal ]  [ {len(database)} ]   {get_link}\n')
                            get_progress_entry.see('end')
                        # STOP HANDLING
                        if len(get_stop) != 0: break
                    except:
                        break
                return database
            # WRITE WORKBOOK
            contents=scraping()
            if max_row > 2: worksheet.range(f'3:{max_row}').clear_contents()
            worksheet.range('A3').value=contents
            # UNMERGE ALL CELLS (prevent sort error)
            data_range=worksheet.range(f'A3:P{len(contents)+2}')
            data_range.api.UnMerge()
            # SORT PRICE (A-Z)
            data_range=worksheet.range(f'A3:P{len(contents)+2}')
            data_range.api.Sort(Key1=worksheet.range(f'H3:H{len(contents)+2}').api, Order1=1, Orientation=1, Header=0)
            # TOP 50 (VISIBLE)
            workbook.sheets['TOP 50'].api.Visible=True
            workbook.sheets['TOP 50'].activate()
            # SAVE WORKBOOK
            workbook.save(f'Data {str(get_excel_filename).title()}.xlsx')
        # LOG PROGRESS (DONE)
        if CTkMessagebox(icon='check', title='SUCCESSFUL..!', message=f'Sort by modal (1688.COM)'):
            get_running_bar.stop()
            get_running_bar.grid_remove()
            get_running_stop.grid_remove()
            get_running_button.grid()