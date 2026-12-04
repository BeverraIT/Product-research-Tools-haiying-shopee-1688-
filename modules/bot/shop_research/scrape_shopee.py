from CTkMessagebox import CTkMessagebox
from DrissionPage.common import Keys
import DrissionPage
import json
import time


# SCRAPE SHOPEE
class scrape_shopee():
    def __init__(self, canvas, datas):

        # SCRAPE OMSET SHOPEE
        def scrape_omset_shopee(shop):
            num=[]
            contents=json.loads(open('json/database.json','r').read())
            omset=0
            for link in contents[shop]:
                if 'shopee' in contents[shop][link]:
                    get_amount=int(contents[shop][link]['shopee']['amount'])
                    omset+=get_amount
            for link in contents[shop]:
                if 'shopee' in contents[shop][link]: contents[shop][link]['shopee']['omset']=int(omset)
                num.append(0)
                get_progress_entry.insert('end', f'[ shop research ]  [ scrape omset by shopee ]  [ {shop} ]  [ {len(num)} ]   {link}\n')
                get_progress_entry.see('end')
            with open('json/database.json','w') as file: file.write(json.dumps(contents, indent=4))

        # HELPER: parse qty text (handle "RB+", "RB", angka biasa)
        def parse_qty(qty_text):
            if not qty_text: return 0
            qty_text=str(qty_text).strip()
            try:
                if 'RB+' in qty_text or 'RB+ terjual' in qty_text:
                    # "10RB+ terjual" → 10000, "1RB+" → 1000
                    num_part=qty_text.replace('RB+ terjual','').replace('RB+','').strip()
                    return int(float(num_part)*1000)
                elif 'RB' in qty_text:
                    num_part=qty_text.replace('RB terjual','').replace('RB','').strip()
                    return int(float(num_part)*1000)
                elif 'Terjual/Bln' in qty_text or 'terjual' in qty_text.lower():
                    num_part=qty_text.replace('Terjual/Bln','').replace('terjual','').strip()
                    return int(float(num_part))
                else:
                    return int(float(qty_text.replace('.','').replace(',','')))
            except:
                return 0

        # HELPER: parse & simpan satu item
        def parse_and_save(item):
            shop_id=int(item['shopid'])
            product_id=int(item['itemid'])
            link=str(f'https://shopee.co.id/product/{shop_id}/{product_id}')
            try: image_1=str(f'https://down-id.img.susercontent.com/file/{item["item_card_displayed_asset"]["images"][0]}')
            except: image_1='null'
            try: image_2=str(f'https://down-id.img.susercontent.com/file/{item["item_card_displayed_asset"]["images"][1]}')
            except: image_2='null'
            try: image_3=str(f'https://down-id.img.susercontent.com/file/{item["item_card_displayed_asset"]["images"][2]}')
            except: image_3='null'
            shop=str(item.get('shop_data',{}).get('shop_name',''))
            # harga: coba beberapa key (price_before_discount, price, min_price)
            try:
                raw_price=(
                    item.get('item_card_display_price',{}).get('price')
                    or item.get('item_card_display_price',{}).get('price_before_discount')
                    or 0
                )
                price=int(raw_price/100000)
            except:
                price=0
            # quantity: coba monthly_sold_count_text lalu fallback ke sold_count
            try:
                qty_text=str(item['item_card_display_sold_count']['monthly_sold_count_text'])
                quantity=parse_qty(qty_text)
            except:
                try: quantity=int(item.get('sold','') or item.get('historical_sold','') or 0)
                except: quantity=0
            amount=int(quantity*price)
            data={
                'image_1': image_1, 'image_2': image_2, 'image_3': image_3,
                'shop': shop, 'price': price, 'quantity': quantity,
                'amount': amount, 'omset': None
            }
            if link not in database[get_scraping_target]:
                database[get_scraping_target].update({link: {'shopee': data}})
            else:
                database[get_scraping_target][link].update({'shopee': data})
            with open('json/database.json','w') as file: file.write(json.dumps(database, indent=4))
            num.append(0)
            get_progress_entry.insert('end', f'[ shop research ]  [ scrape shopee ]  [ {get_scraping_target} ]  [ {len(num)} ]   {link}\n')
            get_progress_entry.see('end')

        # HELPER: ambil item_cards dari packet yang tertangkap (coba berbagai struktur response)
        def extract_item_cards(body):
            if not body or not isinstance(body, dict): return []
            # struktur A: data.centralize_item_card.item_cards  (rcmd_items / get_items)
            try:
                cards=body['data']['centralize_item_card']['item_cards']
                if cards: return cards
            except: pass
            # struktur B: centralize_item_card.item_cards  (sold_out / filter)
            try:
                cards=body['centralize_item_card']['item_cards']
                if cards: return cards
            except: pass
            # struktur C: data.items  (beberapa endpoint lama)
            try:
                cards=body['data']['items']
                if cards: return cards
            except: pass
            return []

        # HELPER: listen & tunggu packet relevan, kembalikan item_cards
        # target_keywords: list keyword yang harus ada di URL packet
        def listen_and_get(url_prefix, nav_url, target_keywords, timeout_per_packet=3, max_packets=30):
            page.listen.start(url_prefix)
            page.get(nav_url)
            found_cards=[]
            for _ in range(max_packets):
                packet=page.listen.wait(timeout=timeout_per_packet)
                if not packet: continue
                url=getattr(packet,'url','') or ''
                # cek apakah URL mengandung salah satu keyword target
                if not any(kw in url for kw in target_keywords): continue
                try:
                    body=packet.response.body
                    cards=extract_item_cards(body)
                    if cards:
                        found_cards=cards
                        break
                except: continue
            page.listen.stop()
            return found_cards

        # NUMBER
        num=[]
        # EXTRACT (CANVAS)
        get_running_bar=canvas[0]
        get_running_button=canvas[1]
        get_running_stop=canvas[2]
        get_progress_entry=canvas[3]
        # EXTRACT (DATAS)
        get_scraping_target=str(datas[0]).split('shopee.co.id/')[1].split('?')[0].split('#')[0]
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
        # GENERATE (READY)
        if get_scraping_target not in database: database.update({get_scraping_target: {}})

        # ── FASE 1: PRODUK AKTIF ──────────────────────────────────────────────────
        # Strategi: buka halaman toko sekali, lalu klik tombol Next pagination di UI.
        # Deteksi selesai: tombol Next disabled ATAU 2x berturut-turut tidak ada item baru.
        get_progress_entry.insert('end', f'[ shop research ]  [ fase 1: produk aktif ]  [ {get_scraping_target} ]\n')
        get_progress_entry.see('end')
        current_page=0
        retry=0
        consecutive_no_new=0
        # buka halaman produk aktif sekali
        page.listen.start('https://shopee.co.id/api/v4/shop/')
        page.get(f'https://shopee.co.id/{get_scraping_target}?page=0&sortBy=sales&tab=0#product_list')
        while len(get_stop) == 0:
            try:
                # kumpulkan packet, cari yang mengandung data produk aktif
                json_contents=[]
                for _ in range(40):
                    packet=page.listen.wait(timeout=3)
                    if not packet: continue
                    url=getattr(packet,'url','') or ''
                    if 'sold_out' in url: continue
                    if not any(kw in url for kw in ['get_items','rcmd_items','item_list']): continue
                    try:
                        cards=extract_item_cards(packet.response.body)
                        if cards:
                            json_contents=cards
                            break
                    except: continue

                if not json_contents:
                    consecutive_no_new+=1
                    get_progress_entry.insert('end', f'[ fase 1 ]  halaman {current_page}: tidak ada data (consecutive={consecutive_no_new})\n')
                    get_progress_entry.see('end')
                    if consecutive_no_new >= 2:
                        get_progress_entry.insert('end', f'[ fase 1 selesai ]  total halaman: {current_page}\n')
                        get_progress_entry.see('end')
                        break
                else:
                    new_count=0
                    for item in json_contents:
                        if len(get_stop) != 0: break
                        try:
                            sid=int(item['shopid']); pid=int(item['itemid'])
                            lnk=f'https://shopee.co.id/product/{sid}/{pid}'
                            is_new=(lnk not in database[get_scraping_target])
                            parse_and_save(item)
                            if is_new: new_count+=1
                        except: continue
                    get_progress_entry.insert('end', f'[ fase 1 ]  halaman {current_page}: {len(json_contents)} item, {new_count} baru\n')
                    get_progress_entry.see('end')
                    if new_count == 0:
                        consecutive_no_new+=1
                        if consecutive_no_new >= 2:
                            get_progress_entry.insert('end', f'[ fase 1 selesai ]  semua duplikat, halaman: {current_page}\n')
                            get_progress_entry.see('end')
                            break
                    else:
                        consecutive_no_new=0

                retry=0
                time.sleep(1)

                # klik tombol next page di UI
                try:
                    next_btn=(
                        page.ele('css:button[aria-label="Next"]', timeout=5)
                        or page.ele('xpath://button[contains(@class,"shopee-icon-button--right")]', timeout=3)
                        or page.ele('xpath://li[contains(@class,"ant-pagination-next")]/button', timeout=3)
                    )
                    if next_btn and next_btn.attr('disabled') is None:
                        next_btn.click()
                        current_page+=1
                    else:
                        get_progress_entry.insert('end', f'[ fase 1 selesai ]  tombol next disabled, halaman: {current_page}\n')
                        get_progress_entry.see('end')
                        break
                except Exception as e_nav:
                    get_progress_entry.insert('end', f'[ fase 1 nav error halaman {current_page} ]  {e_nav}\n')
                    get_progress_entry.see('end')
                    current_page+=1

            except Exception as e:
                retry+=1
                get_progress_entry.insert('end', f'[ fase 1 error halaman {current_page} retry {retry} ]  {e}\n')
                get_progress_entry.see('end')
                if retry >= 3:
                    current_page+=1
                    retry=0
                else:
                    time.sleep(2*retry)

        page.listen.stop()

        # ── FASE 2: PRODUK HABIS (SOLD OUT) ──────────────────────────────────────
        # Tab "Habis" Shopee pakai offset-based pagination (bukan page number).
        # Setiap halaman memuat 30 item. Endpoint: get_shop_items?filter_sold_out=1&offset=N
        # Cara kerja: buka tab sold_out sekali, lalu klik tombol next page di UI
        # sambil listen API — karena nav ke URL yang sama tidak reload data baru.
        ITEMS_PER_PAGE=30
        get_progress_entry.insert('end', f'[ shop research ]  [ fase 2: produk habis ]  [ {get_scraping_target} ]\n')
        get_progress_entry.see('end')
        offset=0
        retry=0
        # buka halaman sold_out pertama kali
        page.listen.start('https://shopee.co.id/api/v4/shop/')
        page.get(f'https://shopee.co.id/{get_scraping_target}?sortBy=sales&tab=sold_out#product_list')
        while len(get_stop) == 0:
            try:
                # kumpulkan semua packet dalam window waktu ini
                json_contents=[]
                for _ in range(40):
                    packet=page.listen.wait(timeout=3)
                    if not packet: continue
                    url=getattr(packet,'url','') or ''
                    if not any(kw in url for kw in ['sold_out','filter_sold_out','get_shop_items','get_items']): continue
                    try:
                        cards=extract_item_cards(packet.response.body)
                        if cards:
                            json_contents=cards
                            break
                    except: continue

                if not json_contents:
                    get_progress_entry.insert('end', f'[ fase 2 selesai ]  total offset: {offset}\n')
                    get_progress_entry.see('end')
                    break

                for item in json_contents:
                    if len(get_stop) != 0: break
                    try: parse_and_save(item)
                    except: continue

                # jika item yang didapat kurang dari ITEMS_PER_PAGE → halaman terakhir
                if len(json_contents) < ITEMS_PER_PAGE:
                    get_progress_entry.insert('end', f'[ fase 2 selesai ]  halaman terakhir offset: {offset}\n')
                    get_progress_entry.see('end')
                    break

                offset+=ITEMS_PER_PAGE
                retry=0
                time.sleep(1)

                # klik tombol next page (>) di UI untuk trigger API load halaman berikutnya
                try:
                    # cari tombol next: bisa berupa button dengan aria-label Next atau icon >
                    next_btn=(
                        page.ele('css:button[aria-label="Next"]', timeout=5)
                        or page.ele('xpath://button[contains(@class,"shopee-icon-button--right")]', timeout=3)
                        or page.ele('xpath://li[contains(@class,"ant-pagination-next")]/button', timeout=3)
                    )
                    if next_btn and next_btn.attr('disabled') is None:
                        next_btn.click()
                    else:
                        # tombol next tidak ada / disabled = halaman terakhir
                        get_progress_entry.insert('end', f'[ fase 2 selesai ]  tidak ada halaman berikutnya\n')
                        get_progress_entry.see('end')
                        break
                except Exception as e_nav:
                    get_progress_entry.insert('end', f'[ fase 2 nav error offset {offset} ]  {e_nav}\n')
                    get_progress_entry.see('end')
                    break

            except Exception as e:
                retry+=1
                get_progress_entry.insert('end', f'[ fase 2 error offset {offset} retry {retry} ]  {e}\n')
                get_progress_entry.see('end')
                if retry >= 3:
                    offset+=ITEMS_PER_PAGE
                    retry=0
                else:
                    time.sleep(2*retry)

        page.listen.stop()

        # SCRAPE OMSET SHOPEE
        if len(get_stop) == 0: scrape_omset_shopee(shop=get_scraping_target)
        # LOG PROGRESS (DONE)
        if CTkMessagebox(icon='check', title='SUCCESSFUL..!', message=f'Scrape {get_scraping_target} (SHOPEE)'):
            get_running_bar.stop()
            get_running_bar.grid_remove()
            get_running_stop.grid_remove()
            get_running_button.grid()
