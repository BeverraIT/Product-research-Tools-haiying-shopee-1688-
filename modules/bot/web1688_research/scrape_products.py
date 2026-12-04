from CTkMessagebox import CTkMessagebox
from playwright.sync_api import Error as PlaywrightError, sync_playwright
import requests
import xlwings
import time
import json
import os
from urllib.parse import urlsplit


# HEADERS
headers={'user-agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36'}


def submit_image_search(page, files, is_captcha_page):
    panel = page.locator('.cgf-image-search-panel:visible').first
    opener = page.locator('[data-tracker="imgPanelOpen.search"]:visible').first
    modern = page.locator('.cgf-image-search-panel').count() or opener.count()
    if modern:
        if not panel.is_visible():
            opener.click(timeout=10000)
        panel.wait_for(state='visible', timeout=10000)
        file_input = panel.locator('input[type="file"]').first
    else:
        file_input = page.locator('input.beacon-upload-input, input[type="file"][accept*=".jpg"]').first

    previous_pages = set(page.context.pages)
    file_input.set_input_files(files, timeout=10000)
    confirm = page.locator('[data-tracker="imageSearch.search"]:visible, button.cgf-image-search:visible').first
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        if (set(page.context.pages) - previous_pages or 'imageId=' in page.url
                or 'imageAddress=' in page.url or is_captcha_page(page)):
            return
        if confirm.is_visible() and confirm.is_enabled():
            confirm.click(timeout=5000)
            return
        if not modern and not page.locator('[data-tracker="imageSearch.search"], button.cgf-image-search').count():
            return
        page.wait_for_timeout(250)
    raise PlaywrightError('Tombol konfirmasi belum siap 20 detik setelah unggah. Periksa panel pencarian gambar.')


def wait_for_results(search_page, stopped, is_captcha, alert, log):
    context = search_page.context
    started = time.monotonic()
    deadline = started + 300
    next_update = started + 10
    captcha_since = None
    while not stopped:
        tabs = [tab for tab in reversed(context.pages) if not tab.is_closed()]
        if not tabs:
            raise PlaywrightError('Browser sudah ditutup.')
        active = tabs[0]
        now = time.monotonic()
        if is_captcha(active):
            if captcha_since is None:
                captcha_since = now
                log('Menunggu verifikasi CAPTCHA di browser.')
                alert()
            if now - captcha_since >= 240:
                raise PlaywrightError('Verifikasi CAPTCHA belum selesai.')
        else:
            if captcha_since is not None:
                deadline = now + 300
                next_update = now + 10
                captcha_since = None
            for tab in tabs:
                host = urlsplit(tab.url).hostname or ''
                new_shop_tab = tab != search_page and (host == '1688.com' or host.endswith('.1688.com'))
                if (new_shop_tab or 'imageId=' in tab.url or 'imageAddress=' in tab.url
                        or 's.1688.com/youyuan/index.htm' in tab.url):
                    if tab == active or not is_captcha(tab):
                        return tab
            if now >= deadline:
                raise PlaywrightError('Halaman hasil pencarian gambar belum terdeteksi dalam 5 menit.')
            if now >= next_update:
                log(f'Masih menunggu halaman hasil ({int(now - started)} detik).')
                next_update = now + 10
        active.wait_for_timeout(500)
    return None


# SCRAPE PRODUCTS
class scrape_products():
    def __init__(self, canvas, datas, limit=1000):
        with sync_playwright() as p:
            # EXTRACT (CANVAS)
            get_running_bar=canvas[0]
            get_running_button=canvas[1]
            get_running_stop=canvas[2]
            get_progress_entry=canvas[3]
            # EXTRACT (DATAS)
            get_stop=datas[3]
            # LOAD IMAGES FROM FOLDER
            def load_images():
                database=[]
                valid_ext=('.jpg','.jpeg','.png','.bmp','.webp')
                # Cari folder 'images' relatif ke lokasi script ini
                script_dir=os.path.dirname(os.path.abspath(__file__))
                images_folder=os.path.join(script_dir, 'images')
                get_progress_entry.insert('end', f'[ 1688 research ]  [ load images ]  Folder: {images_folder}\n')
                get_progress_entry.see('end')
                if os.path.isdir(images_folder):
                    folder_files=sorted([
                        os.path.join(images_folder, f)
                        for f in os.listdir(images_folder)
                        if f.lower().endswith(valid_ext)
                    ])
                    for filepath in folder_files[:3]:
                        database.append(filepath)
                        get_progress_entry.insert('end', f'[ 1688 research ]  [ load images ]  [ {len(database)} ]   {filepath}\n')
                        get_progress_entry.see('end')
                if len(database) == 0:
                    get_progress_entry.insert('end', f'[ 1688 research ]  [ load images ]  [ 0 ]   Folder "images" kosong atau tidak ditemukan!\n')
                    get_progress_entry.see('end')
                return database
            # NOTIFIKASI CAPTCHA — suara + popup
            def captcha_alert():
                import winsound, threading
                # LOG
                get_progress_entry.insert('end', f'[ 1688 research ]  [ CAPTCHA ]  ⚠️ CAPTCHA TERDETEKSI! Selesaikan di browser!\n')
                get_progress_entry.see('end')
                # SUARA BERULANG (di thread terpisah)
                def play_sound():
                    for _ in range(5):
                        winsound.Beep(1000, 500)
                        time.sleep(0.3)
                threading.Thread(target=play_sound, daemon=True).start()
                # POPUP MESSAGEBOX
                CTkMessagebox(icon='warning', title='⚠️ CAPTCHA TERDETEKSI!', message='1688 meminta verifikasi captcha!\nSelesaikan captcha di browser lalu klik OK.')
            # BROWSER
            browser=p.chromium.launch(headless=False, channel='chrome', args=['--force-device-scale-factor=0.7','--disable-blink-features=AutomationControlled','--no-sandbox','--disable-web-security','--disable-features=IsolateOrigins,site-per-process'])
            context=browser.new_context(no_viewport=True)
            context.add_cookies(json.loads(open('cookies/1688.json','r').read()))
            # STEALTH — sembunyikan tanda automation
            context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                window.chrome = {runtime: {}};
                Object.defineProperty(navigator, 'plugins', {get: () => [1,2,3]});
                Object.defineProperty(navigator, 'languages', {get: () => ['zh-CN','zh','en']});
            """)
            page=context.new_page()
            page.set_default_timeout(180000)
            page.goto('https://www.1688.com')
            page.wait_for_timeout(2000)
            # CAPTCHA HANDLING — cek URL dan konten halaman
            def is_captcha_page(pg):
                try:
                    url_check='punish' in pg.url or 'captcha' in pg.url.lower()
                    try:
                        html=pg.content()
                        content_check=(
                            'Please slide to verify' in html
                            or 'Please drag the slider' in html
                            or 'unusual traffic' in html
                            or 'nc_captcha' in html
                            or ('punish' in html and 'x5secdata' in html)
                        )
                    except:
                        content_check=False
                    try:
                        frame_check=any('punish' in f.url for f in pg.frames if f.url)
                    except:
                        frame_check=False
                    return url_check or content_check or frame_check
                except:
                    return False
            captcha_notified=False
            for _ in range(120):
                if is_captcha_page(page):
                    if not captcha_notified:
                        captcha_alert()
                        captcha_notified=True
                    page.wait_for_timeout(2000)
                else:
                    captcha_notified=False
                    break
            page.wait_for_timeout(1000)
            # POPUP HANDLING (old popup)
            try:
                page.locator('xpath=//img[@src="https://gw.alicdn.com/tfs/TB1QZN.CYj1gK0jSZFuXXcrHpXa-200-200.png"]').click(timeout=5000)
                page.wait_for_timeout(1000)
            except:
                pass
            # POPUP HANDLING (currency/language popup — klik "取消" / Cancel)
            try:
                page.locator('xpath=//button[contains(text(),"取消")]').click(timeout=5000)
                page.wait_for_timeout(1000)
            except:
                pass
            # POPUP HANDLING (any overlay modal — klik area luar / press Escape)
            try:
                page.keyboard.press('Escape')
                page.wait_for_timeout(1000)
            except:
                pass
            # LOAD IMAGES FROM FOLDER
            downloaded_files=load_images()
            if len(downloaded_files) == 0:
                return
            # UPLOAD IMAGES — alur baru: panel selalu visible di kanan halaman
            get_progress_entry.insert('end', f'[ 1688 research ]  [ images uploading ]  [ {len(downloaded_files)} ]   Uploading to 1688...\n')
            get_progress_entry.see('end')
            try:
                submit_image_search(page, downloaded_files, is_captcha_page)
            except PlaywrightError as error:
                message = f'Pencarian gambar gagal. {error}'
                get_progress_entry.insert('end', f'[ 1688 research ]  {message}\n')
                get_progress_entry.see('end')
                get_running_bar.stop()
                get_running_bar.grid_remove()
                get_running_stop.grid_remove()
                get_running_button.grid()
                CTkMessagebox(icon='warning', title='Pencarian gambar 1688', message=message)
                return
            # CEK CAPTCHA SETELAH UPLOAD
            captcha_notified=False
            for _ in range(120):
                if is_captcha_page(page):
                    if not captcha_notified:
                        captcha_alert()
                        captcha_notified=True
                    page.wait_for_timeout(2000)
                else:
                    captcha_notified=False
                    break
            # KLIK TOMBOL SEARCH HASIL (jika ada di panel samping)
            for selector in ['xpath=//a[contains(@href,"youyuan")]','xpath=//button[contains(text(),"搜索") or contains(text(),"查看")]','xpath=//div[@class="search-btn"]']:
                try:
                    page.locator(selector).first.click(timeout=3000)
                    page.wait_for_timeout(2000)
                    break
                except:
                    pass
            # WAITING FOR NAVIGATION
            get_progress_entry.insert('end', f'[ 1688 research ]  [ scrape products ]  [ wait ]   Waiting for search results page...\n')
            get_progress_entry.see('end')
            def log_navigation(message):
                get_progress_entry.insert('end', f'[ 1688 research ]  {message}\n')
                get_progress_entry.see('end')

            try:
                page = wait_for_results(page, get_stop, is_captcha_page, captcha_alert, log_navigation)
            except PlaywrightError as error:
                log_navigation(str(error))
                page = None
            if page is None:
                if get_stop:
                    log_navigation('Pencarian dihentikan.')
                get_running_bar.stop()
                get_running_bar.grid_remove()
                get_running_stop.grid_remove()
                get_running_button.grid()
                return
            # LOG CURRENT URL
            get_progress_entry.insert('end', f'[ 1688 research ]  [ scrape products ]  [ wait ]   Current URL: {page.url}\n')
            get_progress_entry.see('end')
            # GET API SESSION (URL)
            # BUILD API URL dari halaman hasil
            raw_url=str(page.url)
            import urllib.parse, re
            # Ambil imageId dari URL jika ada
            image_id_match=re.search(r'imageId=([^&]+)', raw_url)
            image_addr_match=re.search(r'imageAddress=([^&]+)', raw_url)
            image_id_list_match=re.search(r'imageIdList=([^&]+)', raw_url)
            if image_id_match:
                image_id=image_id_match.group(1)
                image_id_list=image_id_list_match.group(1) if image_id_list_match else image_id
                url_api=f'https://search.1688.com/service/imageSearchOfferResultViewService?imageId={image_id}&imageIdList={image_id_list}'
            elif image_addr_match:
                image_addr=image_addr_match.group(1)
                url_api=f'https://search.1688.com/service/imageSearchOfferResultViewService?imageAddress={image_addr}'
            else:
                url_api=raw_url.replace('s.1688.com/youyuan/index.htm','search.1688.com/service/imageSearchOfferResultViewService')
            # SORT KEY — custom order: AAA > AA > A > BBB
            def rating_key(row):
                order={'AAA':0,'AA':1,'A':2,'BBB':3}
                return (order.get(str(row[3]).strip(), 99), -int(row[6]) if str(row[6]).isdigit() else 0)
            # API SCRAPING — fetch dari dalam browser (bypass bot detection)
            pages=[]
            contents=[]
            checkpoint_saved=False
            last_data_time=time.time()
            captcha_timer_alerted=False
            while (len(contents) < limit) and (len(get_stop) == 0):
                try:
                    # CEK TIMER — kalau 30 detik tidak ada data baru, alert captcha
                    if time.time() - last_data_time > 30:
                        if not captcha_timer_alerted:
                            captcha_alert()
                            captcha_timer_alerted=True
                    time.sleep(3)
                    api_call=f'{url_api}&beginPage={len(pages)}&pageSize=40&pageName=image'
                    # Panggil API via fetch() di browser, karena browser sudah lolos captcha
                    fetch_js=(
                        'async (url) => {'
                        '  const r = await fetch(url, {credentials: "include"});'
                        '  const t = await r.text();'
                        '  return {status: r.status, text: t};'
                        '}'
                    )
                    result=page.evaluate(fetch_js, api_call)
                    if 'punish' in result['text'][:500] or 'sessionStorage' in result['text'][:500] or is_captcha_page(page):
                        captcha_alert()
                        # Tunggu sampai captcha selesai
                        for _ in range(120):
                            if not is_captcha_page(page): break
                            page.wait_for_timeout(2000)
                        continue
                    if not 200 <= result['status'] < 300:
                        raise ValueError(f"1688 mengembalikan HTTP {result['status']}")
                    json_response=json.loads(result['text'])
                    json_contents=json_response['data']['data']['offerList']
                    if not json_contents:
                        log_navigation('1688 mengembalikan daftar produk kosong.')
                        break
                    previous_page = len(pages)
                    for i in range(len(json_contents)):
                        quantity_prices=json_contents[i]['tradePrice']['offerPrice']['quantityPrices']
                        if len(quantity_prices) != 0:
                            try:
                                member_credit_url=str(json_contents[i]['company']['memberCreditUrl'])
                                credit_level_text=str(json_contents[i]['company']['creditLevelText'])
                                nama_toko=str(json_contents[i]['company'].get('name',''))
                                product_title=str(json_contents[i]['information']['simpleSubject'])
                                url_detail=str(f'https://detail.1688.com/offer/{json_contents[i]["id"]}.html')
                                historical_sold=int(json_contents[i]['tradeQuantity']['saleQuantity'])
                                lower_price=float(quantity_prices[-1]['valueString'])
                                min_order=str(quantity_prices[-1]['quantity']).replace('≥','')
                                if int(min_order) >= 10:
                                    composite_new_score=float(json_contents[i]['tradeService']['compositeNewScore'])
                                    consultation_score=float(json_contents[i]['tradeService']['consultationScore'])
                                    dispute_score=float(json_contents[i]['tradeService']['disputeScore'])
                                    logistics_score=float(json_contents[i]['tradeService']['logisticsScore'])
                                    return_score=float(json_contents[i]['tradeService']['returnScore'])
                                    tp_year=int(json_contents[i]['tradeService']['tpYear'])
                                    # LISENSI TOKO
                                    try:
                                        biz_code=str(json_contents[i]['company'].get('bizCode',''))
                                        member_id=str(json_contents[i]['company'].get('memberId',''))
                                        lisensi_url=f'https://wp.m.1688.com/page/businessinfor.html?bizCode={biz_code}&memberId={member_id}' if biz_code else ''
                                    except:
                                        lisensi_url=''
                                    # TRUSTED SELLER — dikosongkan
                                    trusted_seller=''
                                    # KOLOM: No, Credit_URL, Rating_Toko, Trusted_Seller, Lisensi_Toko, Lama_Bergabung, Nama_Produk, Link_Produk, Harga_Barang, Min_Order, Terjual, Rating_Keseluruhan, Rating_CS, Rating_Komplain, Rating_Pengiriman, Rating_Retur
                                    # A=No B=Link_Profil C=Rating_Toko D=Trusted_Seller E=Lisensi F=Lama_Bergabung G=Nama_Produk H=Link_Produk I=Harga J=Min_Order K=Terjual L=Rating_Keseluruhan M=Rating_CS N=Rating_Komplain O=Rating_Pengiriman P=Rating_Retur
                                    # TIPE TOKO
                                    try:
                                        is_factory=json_contents[i]['company'].get('isFactory','')
                                        tipe_toko='Pabrik' if str(is_factory).upper()=='Y' else 'Trader'
                                    except:
                                        tipe_toko=''
                                    # REPEAT ORDER
                                    try:
                                        repeat_order=str(json_contents[i]['company'].get('shopRepurchaseRate',''))
                                    except:
                                        repeat_order=''
                                    # A=No B=LinkProfil C=RatingToko D=TrustedSeller E=Lisensi F=LamaBergabung G=NamaProduk H=LinkProduk I=Harga J=MinOrder K=Terjual L=RatingKeseluruhan M=RatingCS N=RatingKomplain O=RatingPengiriman P=RatingRetur Q=TipeToko R=RepeatOrder
                                    # A=No B=LinkProfil C=NamaToko D=RatingToko E=TrustedSeller F=Lisensi G=LamaBergabung H=NamaProduk I=LinkProduk J=Harga K=MinOrder L=Terjual M=RatingKeseluruhan N=RatingCS O=RatingKomplain P=RatingPengiriman Q=RatingRetur R=TipeToko S=RepeatOrder
                                    data=['=ROW()-2', member_credit_url, nama_toko, credit_level_text, trusted_seller, lisensi_url, tp_year, product_title, url_detail, float(lower_price), int(min_order), int(historical_sold), composite_new_score, consultation_score, dispute_score, logistics_score, return_score, tipe_toko, repeat_order]
                                    # UPDATE (CONTENTS)
                                    contents.append(data)
                                    # RESET TIMER & ALERT
                                    last_data_time=time.time()
                                    captcha_timer_alerted=False
                                    # LOG PROGRESS
                                    get_progress_entry.insert('end', f'[ 1688 research ]  [ scrape products ]  [ {len(contents)} ]   {url_detail}\n')
                                    get_progress_entry.see('end')
                                    # SAVE 500 (CHECKPOINT)
                                    if len(contents) == 500 and not checkpoint_saved:
                                        checkpoint_saved=True
                                        import datetime
                                        now=datetime.datetime.now()
                                        tanggal=now.strftime('%d-%m-%Y')
                                        jam=now.strftime('%H.%M')
                                        nama_500=f'Cari Produk 500 Link {tanggal} {jam}.xlsx'
                                        get_progress_entry.insert('end', f'[ 1688 research ]  [ checkpoint ]   Menyimpan 500 link → {nama_500}\n')
                                        get_progress_entry.see('end')
                                        # Sort checkpoint data
                                        contents_cp=sorted(contents, key=rating_key)
                                        for idx, row in enumerate(contents_cp): row[0]=idx+1
                                        with xlwings.App(visible=False) as app_cp:
                                            wb_cp=app_cp.books.open('Cari Produk 1688 Template.xlsx')
                                            ws_cp=wb_cp.sheets['DATA']
                                            max_r=ws_cp.used_range.last_cell.row
                                            if max_r > 2: ws_cp.range(f'3:{max_r}').clear_contents()
                                            ws_cp.range('A3').value=contents_cp
                                            dr=ws_cp.range(f'A3:T{len(contents)+2}')
                                            dr.api.UnMerge()
                                            n_cp=len(contents)
                                            ws_cp.range(f'J3:J{n_cp+2}').number_format='#,##0.00'
                                            ws_cp.range(f'K3:K{n_cp+2}').number_format='#,##0'
                                            ws_cp.range(f'L3:L{n_cp+2}').number_format='#,##0'
                                            wb_cp.save(nama_500)
                                        get_progress_entry.insert('end', f'[ 1688 research ]  [ checkpoint ]   Tersimpan! Melanjutkan scraping...\n')
                                        get_progress_entry.see('end')
                                # PAGES HANDLING
                                pages.append(0)
                                # STOP HANDLING
                                if (len(contents) == limit) or (len(get_stop) != 0): break
                            except (KeyError, IndexError, ValueError, TypeError) as error:
                                log_navigation(f'Data produk gagal dibaca ({type(error).__name__}).')
                                continue
                    if len(pages) == previous_page:
                        log_navigation('Halaman tidak menghasilkan kemajuan. Pengambilan dihentikan.')
                        break
                except Exception as error:
                    log_navigation(f'Pengambilan data berhenti ({type(error).__name__}): {str(error)[:120]}')
                    break
            if not contents:
                message = ('Belum ada produk yang terkumpul. File Excel tidak dibuat. '
                           'Lihat log pengambilan data di atas.')
                log_navigation(message)
                get_running_bar.stop()
                get_running_bar.grid_remove()
                get_running_stop.grid_remove()
                get_running_button.grid()
                CTkMessagebox(icon='warning', title='Hasil kosong', message=message)
                return
            contents.sort(key=rating_key)
            # Re-number kolom A setelah sort
            for idx, row in enumerate(contents): row[0]=idx+1
            # EXCEL REPORTING — simpan file lengkap
            import datetime
            now=datetime.datetime.now()
            tanggal=now.strftime('%d-%m-%Y')
            jam=now.strftime('%H.%M')
            nama_lengkap=f'Cari Produk Lengkap {tanggal} {jam}.xlsx'
            get_progress_entry.insert('end', f'[ 1688 research ]  [ saving ]   Menyimpan {len(contents)} link → {nama_lengkap}\n')
            get_progress_entry.see('end')
            with xlwings.App(visible=False) as app:
                workbook=app.books.open('Cari Produk 1688 Template.xlsx')
                worksheet=workbook.sheets['DATA']
                max_row=worksheet.used_range.last_cell.row
                if max_row > 2: worksheet.range(f'3:{max_row}').clear_contents()
                # WRITE WORKBOOK
                worksheet.range('A3').value=contents
                # UNMERGE ALL CELLS (prevent sort error)
                data_range=worksheet.range(f'A3:T{len(contents)+2}')
                data_range.api.UnMerge()
                # FORMAT NUMBER — Harga (J), Min Order (K), Terjual (L)
                n=len(contents)
                worksheet.range(f'J3:J{n+2}').number_format='#,##0.00'
                worksheet.range(f'K3:K{n+2}').number_format='#,##0'
                worksheet.range(f'L3:L{n+2}').number_format='#,##0'
                # SAVE WORKBOOK
                workbook.save(nama_lengkap)
        # LOG PROGRESS (DONE)
        if CTkMessagebox(icon='check', title='SUCCESSFUL..!', message=f'Scrape products (1688.COM)'):
            get_running_bar.stop()
            get_running_bar.grid_remove()
            get_running_stop.grid_remove()
            get_running_button.grid()