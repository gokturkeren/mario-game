import pygame, sys, os

# === BAŞLATMA ===
pygame.init()
GENISLIK, YUKSEKLIK = 800, 450
ekran = pygame.display.set_mode((GENISLIK, YUKSEKLIK))
pygame.display.set_caption("Mini Mario - Final Sürüm")

saat = pygame.time.Clock()
font_kucuk = pygame.font.SysFont("Arial", 20, bold=True)
font_buyuk = pygame.font.SysFont("Arial", 36, bold=True)

def resim_yukle(yol, boyut):
    if os.path.exists(yol):
        return pygame.transform.scale(pygame.image.load(yol), boyut)
    yuzey = pygame.Surface(boyut); yuzey.fill((200, 200, 200))
    return yuzey

# === GÖRSELLER ===
mario_k = resim_yukle("assets/mario.png", (40, 40))
mario_b = resim_yukle("assets/mario_big.png", (40, 60))
enemy_img = resim_yukle("assets/enemy.png", (40, 40))
turtle_img = resim_yukle("assets/turtle.png", (40, 40))
shell_img = resim_yukle("assets/shell.png", (40, 40))
pipe_img = resim_yukle("assets/pipe.png", (60, 80))
plant_img = resim_yukle("assets/plant.png", (40, 60))
platform_img = resim_yukle("assets/platform.png", (40, 40))
block_img = resim_yukle("assets/block.png", (40, 40))
bayrak_img = resim_yukle("assets/flag.png", (30, 100))
altin_img = resim_yukle("assets/coin.png", (30, 30))

# === DEĞİŞKENLER ===
oyuncu = pygame.Rect(50, 300, 40, 40)
hiz_y = 0
hareket_hizi = 5
zip_gucu = -15
yercekimi = 0.8
can = 3
skor = 0
bolum = 1
kamera_x = 0
guclendi = False
yerde = False
zamanlayici = 30 # Başlangıç değeri

# === YARDIMCI FONKSİYONLAR ===
def buton_ciz(metin, x, y, g, yuks, normal_renk, aktif_renk):
    fare = pygame.mouse.get_pos()
    tiklama = pygame.mouse.get_pressed()
    
    rect = pygame.Rect(x, y, g, yuks)
    renk = aktif_renk if rect.collidepoint(fare) else normal_renk
    
    pygame.draw.rect(ekran, renk, rect, border_radius=10)
    pygame.draw.rect(ekran, (255,255,255), rect, 2, border_radius=10) 
    
    yazi = font_kucuk.render(metin, True, (255, 255, 255))
    ekran.blit(yazi, (x + (g - yazi.get_width()) // 2, y + (yuks - yazi.get_height()) // 2))
    
    if rect.collidepoint(fare) and tiklama[0] == 1:
        return True
    return False

def sahne_ciz(tuslar_basili_mi=False):
    ekran.fill((107, 140, 255)) 

    kamera_x_hesap = max(0, oyuncu.x - 200)

    for p in platformlar:
        for i in range(0, p.width, 40): ekran.blit(platform_img, (p.x + i - kamera_x_hesap, p.y))
    for b in borular: ekran.blit(pipe_img, (b.x - kamera_x_hesap, b.y))
    for bt in bitkiler: ekran.blit(plant_img, (bt.x - kamera_x_hesap, bt.y))
    for d in dusmanlar: ekran.blit(d["resim"], (d["rect"].x - kamera_x_hesap, d["rect"].y))
    for bl in bloklar: ekran.blit(block_img, (bl["rect"].x - kamera_x_hesap, bl["rect"].y))
    for a in altinlar: ekran.blit(altin_img, (a.x - kamera_x_hesap, a.y))
    ekran.blit(bayrak_img, (bayrak.x - kamera_x_hesap, bayrak.y))
    
    m_resim = mario_b if guclendi else mario_k
    keys = pygame.key.get_pressed()
    if keys[pygame.K_a]: 
        m_resim = pygame.transform.flip(m_resim, True, False)
    
    ekran.blit(m_resim, (oyuncu.x - kamera_x_hesap, oyuncu.y))
    
    # GÜNCELLENEN KISIM: SÜRE EKLENDİ
    panel = font_kucuk.render(f"CAN: {can} | SKOR: {skor} | SEVİYE: {bolum} | SÜRE: {int(zamanlayici)}", True, (255, 255, 255))
    pygame.draw.rect(ekran, (0,0,0), (10, 10, panel.get_width()+10, 30), border_radius=5)
    ekran.blit(panel, (15, 15))

def oyun_bitti_ekrani(mesaj):
    sahne_ciz()
    
    yazi = font_buyuk.render(mesaj, True, (255, 50, 50))
    yazi_golge = font_buyuk.render(mesaj, True, (0, 0, 0))
    konum_x = GENISLIK//2 - yazi.get_width()//2
    konum_y = YUKSEKLIK//2 - 100
    
    ekran.blit(yazi_golge, (konum_x + 2, konum_y + 2))
    ekran.blit(yazi, (konum_x, konum_y))
    
    pygame.display.update()
    pygame.time.delay(1000)

    while True:
        overlay = pygame.Surface((GENISLIK, YUKSEKLIK))
        overlay.set_alpha(10)
        overlay.fill((0, 0, 0))
        ekran.blit(overlay, (0,0))

        baslik = font_buyuk.render("OYUN SONU", True, (255, 255, 255))
        ekran.blit(baslik, (GENISLIK//2 - baslik.get_width()//2, 100))

        if buton_ciz("TEKRAR OYNA", GENISLIK//2 - 100, 200, 200, 50, (0, 150, 0), (0, 200, 0)):
            oyun_sifirla()
            return
        
        if buton_ciz("OYUNDAN ÇIK", GENISLIK//2 - 100, 270, 200, 50, (150, 0, 0), (200, 0, 0)):
            pygame.quit(); sys.exit()

        for olay in pygame.event.get():
            if olay.type == pygame.QUIT: pygame.quit(); sys.exit()
        
        pygame.display.update()
        saat.tick(30) 

def oyun_sifirla():
    global can, skor, bolum, guclendi, zip_gucu
    can = 3; skor = 0; bolum = 1; guclendi = False; zip_gucu = -15
    bolum_yukle(bolum)

def bolum_yukle(no):
    # GÜNCELLENEN KISIM: zamanlayici EKLENDİ
    global platformlar, dusmanlar, borular, bitkiler, bloklar, bayrak, altinlar, kamera_x, oyuncu, guclendi, zamanlayici
    kamera_x = 0
    oyuncu.x, oyuncu.y = 50, 100
    bitkiler = []
    zamanlayici = 30 # SÜRE BAŞLANGICI
    
    if no == 1:
        platformlar = [
            pygame.Rect(0, 400, 600, 40),
            pygame.Rect(700, 400, 1200, 40),
            pygame.Rect(300, 280, 200, 40),
            pygame.Rect(600, 200, 200, 40),
            pygame.Rect(1200, 280, 200, 40)
        ]
        borular = [pygame.Rect(800, 320, 60, 80), pygame.Rect(1500, 320, 60, 80)]
        dusmanlar = [
            {"resim": enemy_img, "rect": pygame.Rect(400, 360, 40, 40), "sol": 300, "sag": 550, "hiz": 2, "tip": "goomba"},
            {"resim": turtle_img, "rect": pygame.Rect(1000, 360, 40, 40), "sol": 900, "sag": 1300, "hiz": 1, "tip": "turtle", "durum": "yuruyor"}
        ]
        bloklar = [{"rect": pygame.Rect(350, 150, 40, 40), "used": False}]
        altinlar = [pygame.Rect(320, 240, 30, 30), pygame.Rect(360, 240, 30, 30), pygame.Rect(620, 160, 30, 30)]
        bayrak = pygame.Rect(1800, 300, 30, 100)
    
    elif no == 2:
        platformlar = [
            pygame.Rect(0, 400, 300, 40), pygame.Rect(400, 300, 200, 40),
            pygame.Rect(700, 250, 200, 40), pygame.Rect(1000, 400, 1000, 40)
        ]
        borular = [pygame.Rect(1100, 320, 60, 80), pygame.Rect(1400, 320, 60, 80)]
        dusmanlar = [
            {"resim": turtle_img, "rect": pygame.Rect(1200, 360, 40, 40), "sol": 1150, "sag": 1350, "hiz": 2, "tip": "turtle", "durum": "yuruyor"},
            {"resim": enemy_img, "rect": pygame.Rect(500, 260, 40, 40), "sol": 400, "sag": 600, "hiz": 3, "tip": "goomba"}
        ]
        bloklar = [{"rect": pygame.Rect(800, 150, 40, 40), "used": False}]
        altinlar = [pygame.Rect(450, 250, 30, 30), pygame.Rect(750, 200, 30, 30)]
        bayrak = pygame.Rect(1900, 300, 30, 100)

    elif no == 3:
        platformlar = [
            pygame.Rect(0, 400, 200, 40), pygame.Rect(250, 300, 80, 40),
            pygame.Rect(400, 220, 80, 40), pygame.Rect(550, 300, 80, 40),
            pygame.Rect(700, 400, 1200, 40)
        ]
        borular = [pygame.Rect(800, 320, 60, 80), pygame.Rect(1100, 320, 60, 80), pygame.Rect(1400, 320, 60, 80)]
        dusmanlar = [{"resim": enemy_img, "rect": pygame.Rect(1600, 360, 40, 40), "sol": 1500, "sag": 1800, "hiz": 5, "tip": "goomba"},
                     {"resim": turtle_img, "rect": pygame.Rect(900, 360, 40, 40), "sol": 860, "sag": 1060, "hiz": 2, "tip": "turtle", "durum": "yuruyor", "shell": False},
                     {"resim": turtle_img, "rect": pygame.Rect(1200, 360, 40, 40), "sol": 1160, "sag": 1360, "hiz": 2, "tip": "turtle", "durum": "yuruyor", "shell": False}
                    ]
        altinlar = [pygame.Rect(425, 170, 30, 30)]
        bayrak = pygame.Rect(1800, 300, 30, 100)

bolum_yukle(bolum)

# === ANA OYUN DÖNGÜSÜ ===
while True:
    # GÜNCELLENEN KISIM: ZAMAN AZALTMA
    zamanlayici -= 1/60
    if zamanlayici <= 0:
        oyun_bitti_ekrani("SÜRE DOLDU!")

    for olay in pygame.event.get():
        if olay.type == pygame.QUIT: pygame.quit(); sys.exit()

    tuslar = pygame.key.get_pressed()
    eski_x = oyuncu.x
    if tuslar[pygame.K_a]: oyuncu.x -= hareket_hizi
    if tuslar[pygame.K_d]: oyuncu.x += hareket_hizi
    
    for b in borular:
        if oyuncu.colliderect(b): oyuncu.x = eski_x

    if tuslar[pygame.K_SPACE] and yerde:
        hiz_y = zip_gucu
        yerde = False

    hiz_y += yercekimi
    oyuncu.y += hiz_y

    yerde = False
    for p in platformlar:
        if oyuncu.colliderect(p) and hiz_y > 0:
            oyuncu.bottom = p.top; hiz_y = 0; yerde = True

    for b in borular:
        if oyuncu.colliderect(b):
            if hiz_y > 0 and oyuncu.bottom <= b.top + 15:
                oyuncu.bottom = b.top; hiz_y = 0; yerde = True
                if not any(bt.colliderect(b.x+10, b.y-60, 40, 60) for bt in bitkiler):
                    bitkiler.append(pygame.Rect(b.x + 10, b.y - 60, 40, 60))
            elif hiz_y < 0: oyuncu.top = b.bottom; hiz_y = 0

    for d in dusmanlar[:]:
        d["rect"].x += d["hiz"]
        if d["rect"].x < d["sol"] or d["rect"].x > d["sag"]: d["hiz"] *= -1
        
        if oyuncu.colliderect(d["rect"]):
            if hiz_y > 0 and oyuncu.bottom < d["rect"].centery + 10:
                hiz_y = -12
                if d["tip"] == "goomba": dusmanlar.remove(d)
                elif d["tip"] == "turtle":
                    if d["durum"] == "yuruyor":
                        d["durum"] = "kabuk"; d["resim"] = shell_img; d["hiz"] = 0
                        if oyuncu.centerx < d["rect"].centerx: oyuncu.x -= 20
                        else: oyuncu.x += 20
                    elif d["durum"] == "kabuk":
                        d["durum"] = "firladi"
                        d["hiz"] = 10 if oyuncu.centerx < d["rect"].centerx else -10
            else:
                if d["tip"] == "turtle" and d["durum"] == "kabuk" and d["hiz"] == 0:
                    d["durum"] = "firladi"
                    d["hiz"] = 10 if oyuncu.centerx < d["rect"].centerx else -10
                else:
                    can -= 1
                    if can <= 0: oyun_bitti_ekrani(f"{d['tip'].upper()} ÇARPTI!")
                    else: oyuncu.x, oyuncu.y = 50, 100; hiz_y = 0

    for bt in bitkiler:
        if oyuncu.colliderect(bt): oyun_bitti_ekrani("BİTKİ ISIRDI!")

    for a in altinlar[:]:
        if oyuncu.colliderect(a): altinlar.remove(a); skor += 50

    for bl in bloklar:
        if oyuncu.colliderect(bl["rect"]) and hiz_y < 0:
            if not bl["used"]:
                bl["used"] = True; guclendi = True; oyuncu.height = 60; zip_gucu = -18; hiz_y = 2

    if oyuncu.y > YUKSEKLIK:
        can -= 1
        if can <= 0: oyun_bitti_ekrani("AŞAĞI DÜŞTÜN!")
        else: oyuncu.x, oyuncu.y = 50, 100; hiz_y = 0

    if oyuncu.colliderect(bayrak):
        bolum += 1
        if bolum <= 3: bolum_yukle(bolum)
        else: oyun_bitti_ekrani("OYUN BİTTİ! TEBRİKLER")

    sahne_ciz()
    pygame.display.update()
    saat.tick(60)