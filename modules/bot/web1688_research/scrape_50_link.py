import json
import os
import random
import re
import threading
import time

import winsound
import xlwings
from CTkMessagebox import CTkMessagebox
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright


def _format_data_number_columns(workbook, sheet_names):
    """Display price (J) and sold pieces (L) with two decimal places."""
    if 'DATA' not in sheet_names:
        return False
    data_sheet = workbook.sheets['DATA']
    last_row = data_sheet.used_range.last_cell.row
    if last_row < 3:
        return False
    decimal_separator = workbook.app.api.DecimalSeparator
    for column in ('J', 'L'):
        data_sheet.range(f'{column}3:{column}{last_row}').api.NumberFormatLocal = f'0{decimal_separator}00'
    return True


# SCRAPE 50 LINK
class scrape_50_link():
    def __init__(self, canvas, datas):
        # EXTRACT (CANVAS)
        get_running_bar    = canvas[0]
        get_running_button = canvas[1]
        get_running_stop   = canvas[2]
        get_progress_entry = canvas[3]

        # EXTRACT (DATAS)
        get_excel_file = str(datas[0]).strip()
        get_stop       = datas[1]

        def log(message):
            get_progress_entry.insert('end', f'[ 50 link ]  {message}\n')
            get_progress_entry.see('end')

        class CaptchaDetected(Exception):
            pass

        def is_captcha_page(pg):
            try:
                url_check = 'punish' in pg.url or 'captcha' in pg.url.lower()
                try:
                    html = pg.content()
                    content_check = (
                        'unusual traffic from your network' in html
                        or 'Please slide to verify' in html
                        or 'Please drag the slider' in html
                        or 'Click to feedback' in html
                        or 'nc_captcha' in html
                        or ('punish' in html and 'x5secdata' in html)
                    )
                except Exception:
                    content_check = False
                try:
                    frame_check = any('punish' in f.url for f in pg.frames if f.url)
                except Exception:
                    frame_check = False
                return url_check or content_check or frame_check
            except Exception:
                return False

        def stop_if_captcha(page):
            if is_captcha_page(page):
                raise CaptchaDetected()

        def play_sound():
            for _ in range(5):
                winsound.Beep(1000, 500)
                time.sleep(0.3)

        def run():
            with xlwings.App(visible=False) as app:
                workbook    = app.books.open(get_excel_file)
                sheet_names = [s.name for s in workbook.sheets]
                source_sheet = None

                # Coba DATA 50 LINK dulu
                if 'DATA 50 LINK' in sheet_names:
                    ws_50 = workbook.sheets['DATA 50 LINK']
                    mr_50 = ws_50.used_range.last_cell.row
                    if mr_50 > 2:
                        raw_50 = ws_50.range(f'A3:S{mr_50}').value
                        if not isinstance(raw_50[0], list):
                            raw_50 = [raw_50]
                        # Cek apakah ada baris dengan kolom B yang valid
                        has_valid = any(
                            r[1] and str(r[1]).strip() not in ('', 'None') and '1688.com' in str(r[1])
                            for r in raw_50
                        )
                        if has_valid:
                            source_sheet = 'DATA 50 LINK'
                            all_data = raw_50
                            get_progress_entry.insert('end', f'[ 50 link ]  Membaca dari sheet "DATA 50 LINK": {len(all_data)} baris\n')
                            get_progress_entry.see('end')

                # Fallback ke sheet DATA jika DATA 50 LINK kosong/tidak valid
                if source_sheet is None:
                    if 'DATA' in sheet_names:
                        ws_data = workbook.sheets['DATA']
                        mr_data = ws_data.used_range.last_cell.row
                        if mr_data > 2:
                            raw_data = ws_data.range(f'A3:S{mr_data}').value
                            if not isinstance(raw_data[0], list):
                                raw_data = [raw_data]
                            source_sheet = 'DATA'
                            all_data = raw_data
                            get_progress_entry.insert('end', f'[ 50 link ]  Sheet "DATA 50 LINK" tidak ada / kosong, fallback ke sheet "DATA": {len(all_data)} baris\n')
                            get_progress_entry.see('end')

                if source_sheet is None:
                    raise ValueError('Sheet DATA 50 LINK dan DATA kosong.')
                if workbook.api.ReadOnly:
                    raise ValueError('File Excel read-only. Tutup file di Excel lalu jalankan ulang.')

                if _format_data_number_columns(workbook, sheet_names):
                    workbook.save()

                worksheet = workbook.sheets[source_sheet]
                pending = []
                visited_shops = {}
                completed = 0
                for excel_row, row in enumerate(all_data, start=3):
                    profile = str(row[1] or '').strip()
                    if '1688.com' not in profile:
                        continue
                    domain = re.search(r'(https?://[^/]+\.1688\.com)', profile)
                    shop = domain.group(1) if domain else profile
                    if row[4] in ('Ada Logo', 'Tidak Ada'):
                        completed += 1
                        visited_shops[shop] = row[4]
                    else:
                        pending.append((excel_row, shop))

                log(f'{completed} baris sudah tersimpan. Tersisa {len(pending)} baris.')
                if not pending:
                    return 'Semua baris dengan link valid sudah diproses.'
                with sync_playwright() as p:
                    browser = p.chromium.launch(
                        headless=False,
                        channel='chrome',
                        args=[
                            '--force-device-scale-factor=0.7',
                            '--disable-blink-features=AutomationControlled',
                        ],
                    )
                    context = browser.new_context(no_viewport=True)

                    # Load cookies
                    script_dir   = os.path.dirname(os.path.abspath(__file__))
                    cookies_path = os.path.join(script_dir, '..', '..', '..', 'cookies', '1688.json')
                    try:
                        with open(cookies_path, 'r') as f:
                            context.add_cookies(json.loads(f.read()))
                    except Exception:
                        pass

                    context.add_init_script("""
                        Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                        window.chrome = {runtime: {}};
                        Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3]});
                        Object.defineProperty(navigator, 'languages', {get: () => ['zh-CN', 'zh', 'en']});
                    """)

                    page = context.new_page()
                    page.set_default_timeout(30000)

                    # Pemanasan — buka 1688.com terlebih dahulu
                    get_progress_entry.insert('end', '[ 50 link ]  Membuka 1688.com...\n')
                    get_progress_entry.see('end')
                    page.goto('https://www.1688.com', wait_until='domcontentloaded', timeout=30000)
                    page.wait_for_timeout(3000)
                    stop_if_captcha(page)
                    page.mouse.wheel(0, 300)
                    page.wait_for_timeout(2000)
                    page.mouse.wheel(0, -100)
                    page.wait_for_timeout(1000)
                    get_progress_entry.insert('end', '[ 50 link ]  Siap, mulai scraping...\n')
                    get_progress_entry.see('end')

                    for excel_row, shop in pending:
                        if get_stop:
                            return 'Dihentikan. Jalankan lagi dengan file Excel yang sama untuk lanjut.'
                        trusted = visited_shops.get(shop)
                        if trusted is None:
                            log(f'Baris {excel_row}: {shop}')
                            page.goto(shop, wait_until='domcontentloaded', timeout=30000)
                            page.wait_for_timeout(4000)
                            stop_if_captcha(page)
                            try:
                                page.wait_for_selector('xpath=//img[@id="pcV2SellerTagLogo"]', timeout=3000)
                                has_logo = True
                            except PlaywrightTimeoutError:
                                has_logo = False
                            html = page.content()
                            stop_if_captcha(page)
                            has_logo = (has_logo or 'bizCode=winport' in html
                                        or 'O1CN018b1zLS1wEurq13P6s_!!6000000006277' in html)
                            trusted = 'Ada Logo' if has_logo else 'Tidak Ada'

                        worksheet.range(f'E{excel_row}').value = trusted
                        workbook.save()
                        log(f'Baris {excel_row} tersimpan: {trusted}')
                        if shop not in visited_shops:
                            visited_shops[shop] = trusted
                            time.sleep(random.randint(3, 6))
                    return f'Selesai. {len(pending)} baris baru tersimpan.'

        try:
            message = run()
            log(message)
            CTkMessagebox(icon='info', title='Scrape 50 Link', message=message)
        except CaptchaDetected:
            message = 'Berhenti karena CAPTCHA. Setelah verifikasi, jalankan Scrape 50 Link lagi dengan file Excel yang sama.'
            log(message)
            threading.Thread(target=play_sound, daemon=True).start()
            CTkMessagebox(icon='warning', title='CAPTCHA 1688', message=message)
        except Exception as error:
            message = f'Proses berhenti: {error}. Periksa file lalu jalankan lagi untuk lanjut.'
            log(message)
            CTkMessagebox(icon='warning', title='Scrape 50 Link', message=message)
        finally:
            get_running_bar.stop()
            get_running_bar.grid_remove()
            get_running_stop.grid_remove()
            get_running_button.grid()
