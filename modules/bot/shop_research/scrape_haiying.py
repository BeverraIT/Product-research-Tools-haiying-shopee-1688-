from CTkMessagebox import CTkMessagebox
from DrissionPage.common import Keys
import DrissionPage
import json


# SCRAPE HAIYING
class scrape_haiying():
    def __init__(self, canvas, datas):
        # SCRAPE OMSET (HAIYING)
        def scrape_omset_haiying(shop):
            # NUMBER
            num=[]
            # CONTENTS
            contents=json.loads(open('json/database.json','r').read())
            # SETTING
            page.get('https://www.haiyingshuju.com/haiyingshopee/index.html#/shopee/storesearch')
            page.wait(2)
            page.ele('xpath=(//div[@role="tablist"]/div)[3]').click()
            page.wait(2)
            # SCRAPPING
            db_scrapping=[]
            def scrapping(shop_id):
                page.ele('xpath=//input[@class="diy_input" and @placeholder=""]').input(Keys.CTRL_A)
                page.wait(2)
                page.ele('xpath=//input[@class="diy_input" and @placeholder=""]').input(shop_id)
                page.wait(2)
                page.ele('xpath=//button[@class="el-button search_but sea_but"]').click()
                page.wait(2)
                omset=page.ele('xpath=(//td[@rowspan="1" and @colspan="1"])[7]')
                omset=str(omset.text).replace(',','')
                return omset
            # GENERATE
            for link in contents[shop]:
                # EXTRACT
                get_shop_id=str(link).split('/')[4]
                if get_shop_id not in db_scrapping:
                    db_scrapping.append(get_shop_id)
                    get_omset=scrapping(get_shop_id)
                # UPDATE (DATA)
                if 'haiying' in contents[shop][link]: contents[shop][link]['haiying']['omset']=int(get_omset)
                # LOG PROGRESS
                num.append(0)
                get_progress_entry.insert('end', f'[ shop research ]  [ scrape omset by haiying ]  [ {shop} ]  [ {len(num)} ]   {link}\n')
                get_progress_entry.see('end')
            # SAVE (JSON)
            with open('json/database.json','w') as file: file.write(json.dumps(contents, indent=4))
        # NUMBER
        num=[]
        # EXTRACT (CANVAS)
        get_running_bar=canvas[0]
        get_running_button=canvas[1]
        get_running_stop=canvas[2]
        get_progress_entry=canvas[3]
        # EXTRACT (DATAS)
        get_scraping_target=str(datas[0]).split('shopee.co.id/')[1].split('?')[0]
        get_stop=datas[1]
        # DATABASE
        database=json.loads(open('json/database.json','r').read())
        # BROWSER
        options=DrissionPage.ChromiumOptions()
        options.set_argument('--force-device-scale-factor=0.7')
        page=DrissionPage.ChromiumPage(options.incognito())
        page.set.cookies(json.loads(open('cookies/shopee.json','r').read()))
        page.set.timeouts(100)
        page.set.window.max()
        # LOGIN
        page.get('https://www.haiyingshuju.com/index.html#/')
        page.wait(2)
        page.ele('xpath=(//div[@class="login_icon el-input el-input--prefix"]//input)[1]').input('81372246963')
        page.wait(2)
        page.ele('xpath=(//div[@class="login_icon el-input el-input--prefix"]//input)[2]').input('admin123')
        page.wait(2)
        page.ele('xpath=//button[@class="login_but login_but_dl"]').click()
        page.wait(2)
        page.ele('xpath=//div[@class="user-box fright"]')
        page.wait(2)
        # SETTING
        page.get('https://www.haiyingshuju.com/haiyingshopee/index.html#/shopee/productsearch')
        page.wait(2)
        try:
            page.ele('xpath=//button[@aria-label="Close" and @class="el-message-box__headerbtn"]', timeout=10).click()
            page.wait(2)
        except:
            pass
        page.ele('xpath=(//div[@role="tablist"]/div)[3]').click()
        page.wait(2)
        button=page.ele('xpath=//button[@class="el-button search_up el-button--text"]')
        if 'el-icon-arrow-down' in str(button.inner_html): button.click(); page.wait(2)
        page.ele('xpath=(//div[@class="from_box"]//input[@class="diy_input" and @placeholder])[4]').input(Keys.CTRL_A)
        page.wait(2)
        page.ele('xpath=(//div[@class="from_box"]//input[@class="diy_input" and @placeholder])[4]').input(get_scraping_target)
        page.wait(2)
        page.ele('xpath=//button[@class="el-button search_but sea_but"]').click()
        page.wait(2)
        page.ele('xpath=//span[@class="el-pagination__sizes"]//input').click()
        page.wait(2)
        page.ele('xpath=(//ul[@class="el-scrollbar__view el-select-dropdown__list"]/li[3])[5]').click()
        page.wait(2)
        # PAGE HANDLING
        if get_scraping_target not in database: database.update({get_scraping_target: {}})
        pages=[]; db_haiying=[]
        for link in database[get_scraping_target]:
            if (link not in db_haiying) and ('haiying' in database[get_scraping_target][link]): db_haiying.append(0)
        for _ in range(int(len(db_haiying)//100)):
            pages.append(0)
            for _ in range(100): num.append(0)
        # GENERATE
        while len(get_stop) == 0:
            try:
                pages.append(0)
                if len(pages) != 1:
                    # if 'disabled' in str(page.ele('xpath=//button[@class="btn-next"]').html): break
                    page.ele('xpath=//input[@type="number"]').input(Keys.CTRL_A)
                    page.wait(2)
                    page.ele('xpath=//input[@type="number"]').input(str(len(pages)))
                    page.wait(2)
                    page.ele('xpath=//input[@type="number"]').input(Keys.ENTER)
                    page.wait(2)
                    page.ele(f'xpath=//li[@class="number active" and text()="{len(pages)}"]').click()
                    page.wait(2)

                for i in range(1,101):
                    try:
                        # SHOP ID
                        shop_id=page.ele(f'xpath=(//td[@class="el-table_1_column_11 is-center  el-table__cell"]//p[2])[{i}]', timeout=10)
                        page.scroll.to_see(shop_id)
                        shop_id=str(shop_id.text).split('：')[1]
                        # PRODUCT ID
                        product_id=page.ele(f'xpath=(//td[@class="el-table_1_column_2 is-center  is-hidden el-table__cell"]//div[@class="shop_title_text"]/p[1])[{i}]')
                        page.scroll.to_see(product_id)
                        product_id=str(product_id.text).split('：')[1]
                        # LINK
                        link=str(f'https://shopee.co.id/product/{shop_id}/{product_id}')
                        # IMAGE (1)
                        image_1=page.ele(f'xpath=(//td[@class="el-table_1_column_2 is-center  el-table__cell"]//img)[{i}]')
                        page.scroll.to_see(image_1)
                        image_1=str(image_1.attr('src')).replace('s-cf-id.shopeesz.com','down-id.img.susercontent.com').replace('_tn','')
                        # IMAGE (2)
                        image_2='null'
                        # IMAGE (3)
                        image_3='null'
                        # SHOP
                        shop=page.ele(f'xpath=(//td[@class="el-table_1_column_11 is-center  el-table__cell"]//p[1])[{i}]')
                        page.scroll.to_see(shop)
                        shop=str(shop.text).split('：')[1]
                        # PRICE
                        price=page.ele(f'xpath=(//td[@class="el-table_1_column_3 is-center  is-hidden el-table__cell"])[{i}]')
                        page.scroll.to_see(price)
                        price=str(price.text).replace(',','')
                        # QUANTITY
                        quantity=page.ele(f'xpath=(//td[@class="el-table_1_column_7_column_8 is-center cell-adj el-table__cell"])[{i}]')
                        page.scroll.to_see(quantity)
                        quantity=str(quantity.text).replace(',','')
                        # AMOUNT
                        amount=page.ele(f'xpath=(//td[@class="el-table_1_column_7_column_9 is-center cell-adj el-table__cell"])[{i}]')
                        page.scroll.to_see(amount)
                        amount=str(amount.text).replace(',','')
                        # UPDATE (DATA)
                        if link not in database[get_scraping_target]:
                            data={'image_1': image_1, 'image_2': image_2, 'image_3': image_3, 'shop': str(shop), 'price': str(price), 'quantity': int(quantity), 'amount': int(amount), 'omset': None}
                            database[get_scraping_target].update({link: {'haiying': data}})
                        elif link in database[get_scraping_target]:
                            data={'image_1': image_1, 'image_2': image_2, 'image_3': image_3, 'shop': str(shop), 'price': str(price), 'quantity': int(quantity), 'amount': int(amount), 'omset': None}
                            database[get_scraping_target][link].update({'haiying': data})
                        # SAVE (JSON)
                        with open('json/database.json','w') as file: file.write(json.dumps(database, indent=4))
                        # LOG PROGRESS
                        num.append(0)
                        get_progress_entry.insert('end', f'[ shop research ]  [ scrape haiying ]  [ {get_scraping_target} ]  [ {len(num)} ]   {link}\n')
                        get_progress_entry.see('end')
                        # STOP HANDLING
                        if len(get_stop) != 0: break
                    except:
                        break
            except:
                break
        # SCRAPE OMSET HAIYING
        if len(get_stop) == 0: scrape_omset_haiying(shop=get_scraping_target)
        # LOG PROGRESS (DONE)
        if CTkMessagebox(icon='check', title='SUCCESSFUL..!', message=f'Scrape {get_scraping_target} (HAIYING)'):
            get_running_bar.stop()
            get_running_bar.grid_remove()
            get_running_stop.grid_remove()
            get_running_button.grid()