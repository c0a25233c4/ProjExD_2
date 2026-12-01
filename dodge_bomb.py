import os
import sys
import pygame as pg
import random
import time


WIDTH, HEIGHT = 1100, 650
os.chdir(os.path.dirname(os.path.abspath(__file__)))
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0)
    }

def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内に収まっているかを判定する
    """
    yoko, tate = True, True

    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False

    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False

    return yoko, tate

def gameover(screen: pg.Surface) -> None:
    """
    ゲームオーバー画面を5秒間表示する
    """
    # 黒いSurfaceを作成
    black = pg.Surface((WIDTH, HEIGHT))
    black.fill((0, 0, 0))

    # 透明度を設定
    black.set_alpha(255)

    # Game Overの文字を作成
    font = pg.font.Font(None, 80)
    txt = font.render("Game Over", True, (255, 255, 255))

    # 泣いているこうかとん画像をロード
    kk_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)

    # 画像と文字の位置を設定
    kk_rct1 = kk_img.get_rect()
    kk_rct1.center = (WIDTH // 2 - 200, HEIGHT // 2)
    kk_rct2 = kk_img.get_rect()
    kk_rct2.center = (WIDTH // 2 + 200, HEIGHT // 2)

    txt_rct = txt.get_rect()
    txt_rct.center = (WIDTH // 2, HEIGHT // 2)

    # 黒いSurfaceに画像と文字を貼り付け
    black.blit(kk_img, kk_rct1)
    black.blit(kk_img, kk_rct2)
    black.blit(txt, txt_rct)

    # ゲーム画面に貼り付け
    screen.blit(black, (0, 0))

    # 画面更新
    pg.display.update()

    # 5秒間表示
    time.sleep(5)

def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    大きさの異なる爆弾画像と加速度を準備する
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)

    bb_accs = [a for a in range(1, 11)]

    return bb_imgs, bb_accs

def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動方向に対応したこうかとん画像の辞書を返す
    """
    base_img = pg.image.load("fig/3.png")

    kk_imgs = {
        (0, 0): pg.transform.rotozoom(base_img, 0, 0.9),
        (0, -5): pg.transform.rotozoom(pg.transform.flip(base_img, True, False), 90, 0.9),
        (0, +5): pg.transform.rotozoom(pg.transform.flip(base_img, True, False), -90, 0.9),
        (-5, 0): pg.transform.rotozoom(base_img, 0, 0.9),
        (+5, 0): pg.transform.rotozoom(pg.transform.flip(base_img, True, False), 0, 0.9),
        (-5, -5): pg.transform.rotozoom(base_img, -45, 0.9),
        (+5, -5): pg.transform.rotozoom(pg.transform.flip(base_img, True, False), 45, 0.9),
        (-5, +5): pg.transform.rotozoom(base_img, 45, 0.9),
        (+5, +5): pg.transform.rotozoom(pg.transform.flip(base_img, True, False), -45, 0.9)
    }

    return kk_imgs

def calc_orientation(org: pg.Rect, dst: pg.Rect, current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    爆弾がこうかとんを追いかけるための速度ベクトルを計算する
    """
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery

    norm = (dx**2 + dy**2)**0.5

    if norm < 500:
        return current_xy

    vx = dx / norm * (50**0.5)
    vy = dy / norm * (50**0.5)

    return vx, vy

def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))

    bg_img = pg.image.load("fig/pg_bg.jpg")

    # こうかとん
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    # 爆弾
    bb_imgs, bb_accs = init_bb_imgs()
    bb_img = bb_imgs[0]
    bb_rct = bb_img.get_rect()
    bb_rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
    
    vx, vy = +5, +5

    clock = pg.time.Clock()
    tmr = 0

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
            
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]

        for key in DELTA:
            if key_lst[key]:
                sum_mv[0] += DELTA[key][0]
                sum_mv[1] += DELTA[key][1]

        old_rct = kk_rct.copy()
        kk_rct.move_ip(sum_mv)

        if not all(check_bound(kk_rct)):
            kk_rct = old_rct

        # 移動量に対応する画像に切り替える
        kk_img = kk_imgs[tuple(sum_mv)]
        # 画像変更後も位置を維持する
        kk_rct = kk_img.get_rect(center=kk_rct.center)
        # 爆弾の追従方向を計算
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))

        # 時間に応じた爆弾の状態変化
        idx = min(tmr // 500, 9)
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]

        bb_img = bb_imgs[idx]

        # 加速度を適用
        avx = vx * bb_accs[idx]
        avy = vy * bb_accs[idx]

        # 爆弾を移動
        bb_rct.move_ip(avx, avy)

        # 爆弾のサイズ変更（中心位置は維持）
        center = bb_rct.center
        bb_rct.size = bb_img.get_rect().size
        bb_rct.center = center

        # 爆弾の移動
        bb_rct.move_ip(avx, avy)

        yoko, tate = check_bound(bb_rct)

        if not yoko:
            vx *= -1

        if not tate:
            vy *= -1

        screen.blit(bb_img, bb_rct)
        screen.blit(kk_img, kk_rct)

        if kk_rct.colliderect(bb_rct):
            gameover(screen)
            return
        
        pg.display.update()

        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
