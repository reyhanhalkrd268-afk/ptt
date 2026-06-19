from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
import requests

API_CONFIG = {
    "2": "https://arastir.vip/api/tc.php?tc=",
    "3": "https://arastir.vip/api/tcgsm.php?tc=",
    "4": "https://arastir.vip/api/gsmtc.php?gsm=",
    "5": "https://arastir.vip/api/adres.php?tc=",
    "6": "https://arastir.vip/api/isyeri.php?tc=",
    "7": "https://wazely.vercel.app/api/trlog?site={site}",
    "8": "https://wazely.vercel.app/api/fakeNitro?count=",
    "9": "https://jsonapi-shvjsbet.manus.space/api/search?id="
}

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        query_params = parse_qs(parsed_url.query)
        
        secim = query_params.get('secim', [''])[0]
        deger = query_params.get('deger', [''])[0]
        adi = query_params.get('adi', [''])[0]
        soyadi = query_params.get('soyadi', [''])[0]
        il = query_params.get('il', [''])[0]
        ilce = query_params.get('ilce', [''])[0]
        is_discord = query_params.get('is_discord', ['false'])[0].lower() == 'true'

        hedef_url = ""
        
        if secim == "1":
            hedef_url = f"https://arastir.vip/api/adsoyad.php?adi={adi}&soyadi={soyadi}"
            if il: hedef_url += f"&il={il}"
            if ilce: hedef_url += f"&ilce={ilce}"
        elif secim in API_CONFIG:
            if secim == "7":
                hedef_url = API_CONFIG["7"].format(site=deger.lower())
            else:
                hedef_url = f"{API_CONFIG[secim]}{deger}"

        if not hedef_url:
            self.send_response(400)
            self.end_headers()
            return

        # Sunucu engellemelerini aşmak için tarayıcı başlığı ekliyoruz
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*"
        }

        try:
            cevap = requests.get(hedef_url, headers=headers, timeout=12)
            
            # Özel Discord ID Kontrol Koşulu
            if is_discord:
                if cevap.status_code != 200 or not cevap.text.strip() or "error" in cevap.text.lower() or "false" in cevap.text.lower():
                    self.send_response(404)
                    self.send_header('Content-type', 'text/plain; charset=utf-8')
                    self.end_headers()
                    self.wfile.write("[!] Bulamadım Yarram".encode('utf-8'))
                    return

            # Başarılı yanıt durumu
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(cevap.content)

        except Exception as e:
            # Hata durumunda teknik detayı ekrana basıyoruz
            self.send_response(200)
            self.send_header('Content-type', 'application/json; charset=utf-8')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            hata_mesaji = {
                "hata": "Sunucu Bağlantı Hatası",
                "detay": str(e),
                "hedef_url": hedef_url
            }
            self.wfile.write(json.dumps(hata_mesaji, ensure_ascii=False).encode('utf-8'))