# -*- coding: utf-8 -*-
"""
EL PUENTE DEL BOSQUE  /  DIE WALDBRUECKE  /  THE FOREST BRIDGE
==============================================================
Un explorador (o dos) defiende un puente colgante. Los animales del otro
extremo se transforman en personas armadas y avanzan. Dispara para
derrotarlos: al matarlos recibes su ALMA (fuerza) y a veces su ARMA.
Ve al BOSQUE (E) a recoger manzanas que revivan tus corazones.

- 1 jugador o 2 jugadores.
- Escribe tu nombre; aparece sobre tu explorador y en la victoria: SIEGER <nombre>.
- Partida de 5 minutos maximo (pensado para un niño de 4 años).
- Durante los 5 minutos amanece y anochece: sale el sol y luego la luna.
- Puntaje visible y guardado en 'puntajes.json'.
- Tres idiomas: Español / Deutsch / English.

CONTROLES
  Jugador 1 : W / S mover     ESPACIO disparar
  Jugador 2 : ↑ / ↓ mover     CTRL DERECHO disparar
  E: entrar/salir del bosque    P: pausa    ESC: salir
"""

import json
import math
import os
import random
import sys
from datetime import datetime

import pygame

# ----------------------------------------------------------------------------
ANCHO, ALTO = 960, 600
FPS = 60
DURACION = 5 * 60          # 5 minutos en segundos

# Geometria del puente: la plataforma transitable (banda horizontal de tablones)
DECK_TOP = 308
DECK_BOTTOM = 482
PLAYER_MIN_Y = DECK_TOP + 30
PLAYER_MAX_Y = DECK_BOTTOM - 28
ENEMY_MIN_Y = DECK_TOP + 34
ENEMY_MAX_Y = DECK_BOTTOM - 30
PLAYER_X_MIN = 70
PLAYER_X_MAX = int(ANCHO * 0.60)  # el jugador puede avanzar hasta el 60% del puente
# bordes del puente: si el jugador los cruza, se cae al abismo y pierde
FALL_TOP = DECK_TOP + 4
FALL_BOTTOM = DECK_BOTTOM - 4

# ------ Restriccion de dias -------------------------------------------------
# El juego SOLO se puede jugar los sabados, y el 23 de setiembre queda excluido.
# Pon esto en True solo para probar el juego cualquier dia.
IGNORAR_RESTRICCION_DIA = False
DIAS_SEMANA = {
    "es": ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"],
    "de": ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"],
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
}
# Carpeta donde guardar los puntajes: junto al .exe si esta empaquetado,
# o junto al script si se corre con Python.
if getattr(sys, "frozen", False):
    DIR = os.path.dirname(sys.executable)
else:
    DIR = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_PUNTAJES = os.path.join(DIR, "puntajes.json")

# Colores base
NEGRO       = (12, 14, 18)
BLANCO      = (240, 240, 240)
GRIS        = (90, 95, 105)
GRIS_CLARO  = (150, 155, 165)
VERDE       = (70, 160, 70)
VERDE_OSC   = (30, 80, 40)
MARRON      = (110, 75, 45)
MARRON_OSC  = (70, 48, 28)
ROJO        = (200, 60, 60)
ROJO_VIVO   = (235, 70, 60)
AMARILLO    = (235, 205, 80)
AZUL        = (90, 150, 230)
AZUL_P2     = (90, 160, 230)
VERDE_P1    = (70, 175, 90)

# ----------------------------------------------------------------------------
# Idiomas
# ----------------------------------------------------------------------------
IDIOMAS = {
    "es": {
        "nombre_idioma": "Español",
        "titulo": "EL PUENTE DE LEO",
        "elige_idioma": "Elige idioma / Sprache / Language",
        "elige_modo": "Elige modo de juego",
        "un_jugador": "1 JUGADOR",
        "dos_jugadores": "2 JUGADORES",
        "escribe_nombre": "Escribe el nombre del {q}:",
        "jugador": "Jugador",
        "enter_seguir": "ENTER para continuar",
        "sieger": "SIEGER",
        "empate": "EMPATE",
        "game_over": "FIN DEL JUEGO",
        "puntaje": "Puntos",
        "tiempo": "Tiempo",
        "oleada": "Oleada",
        "arma": "Arma",
        "fuerza": "Fuerza",
        "bosque": "BOSQUE",
        "puente": "PUENTE",
        "e_zona": "E: cambiar de zona",
        "mejores": "MEJORES PUNTAJES",
        "otra_vez": "Pulsa cualquier tecla para jugar otra vez",
        "esc_menu": "ESC para salir",
        "controles": "CONTROLES",
        "ctrl_j1": "Jugador 1 (verde):  W A S D mover    ESPACIO disparar",
        "ctrl_j2": "Jugador 2 (azul):   Flechas mover    ENTER o CTRL-DER disparar",
        "ctrl_uno": "Mover: W A S D o Flechas      Disparar: ESPACIO",
        "mover_medio": "Puedes avanzar hasta la mitad del puente",
        "ctrl_extra": "E: ir al bosque    P: pausa    ESC: salir",
        "cuidado_borde": "¡No te salgas del puente o te caeras!",
        "caida": "¡{q} se cayo del puente!",
        "solo_sabados": "Este juego solo se puede jugar los SABADOS",
        "hoy_es": "Hoy es",
        "vuelve_sabado": "Vuelve el proximo sabado :)",
        "salir_esc": "Pulsa ESC para salir",
        "papas_prueba": "(papas: escriban la contrasena para probar)",
        "recoge_manzanas": "Recoge manzanas para recuperar corazones",
        "de_dia": "Amanece",
        "de_noche": "Anochece",
        "pausa": "PAUSA",
        "continuar": "P para continuar",
        "cualquier_tecla": "Pulsa una tecla para empezar",
    },
    "de": {
        "nombre_idioma": "Deutsch",
        "titulo": "LEOS BRUECKE",
        "elige_idioma": "Sprache / Idioma / Language",
        "elige_modo": "Spielmodus waehlen",
        "un_jugador": "1 SPIELER",
        "dos_jugadores": "2 SPIELER",
        "escribe_nombre": "Name von {q}:",
        "jugador": "Spieler",
        "enter_seguir": "ENTER zum Fortfahren",
        "sieger": "SIEGER",
        "empate": "UNENTSCHIEDEN",
        "game_over": "SPIEL VORBEI",
        "puntaje": "Punkte",
        "tiempo": "Zeit",
        "oleada": "Welle",
        "arma": "Waffe",
        "fuerza": "Staerke",
        "bosque": "WALD",
        "puente": "BRUECKE",
        "e_zona": "E: Zone wechseln",
        "mejores": "BESTE PUNKTE",
        "otra_vez": "Beliebige Taste zum Nochmalspielen",
        "esc_menu": "ESC zum Beenden",
        "controles": "STEUERUNG",
        "ctrl_j1": "Spieler 1 (gruen):  W A S D bewegen   LEER schiessen",
        "ctrl_j2": "Spieler 2 (blau):   Pfeile bewegen   ENTER o. STRG-R schiessen",
        "ctrl_uno": "Bewegen: W A S D oder Pfeile     Schiessen: LEER",
        "mover_medio": "Du kannst bis zur Bruecken-Mitte vorruecken",
        "ctrl_extra": "E: Wald    P: Pause    ESC: Beenden",
        "cuidado_borde": "Bleib auf der Bruecke, sonst faellst du!",
        "caida": "{q} ist von der Bruecke gefallen!",
        "solo_sabados": "Dieses Spiel kann nur SAMSTAGS gespielt werden",
        "hoy_es": "Heute ist",
        "vuelve_sabado": "Komm naechsten Samstag wieder :)",
        "salir_esc": "ESC zum Beenden druecken",
        "papas_prueba": "(Eltern: Passwort eingeben zum Testen)",
        "recoge_manzanas": "Sammle Aepfel um Herzen zu heilen",
        "de_dia": "Es wird Tag",
        "de_noche": "Es wird Nacht",
        "pausa": "PAUSE",
        "continuar": "P zum Fortfahren",
        "cualquier_tecla": "Taste druecken zum Starten",
    },
    "en": {
        "nombre_idioma": "English",
        "titulo": "LEO'S BRIDGE",
        "elige_idioma": "Language / Idioma / Sprache",
        "elige_modo": "Choose game mode",
        "un_jugador": "1 PLAYER",
        "dos_jugadores": "2 PLAYERS",
        "escribe_nombre": "Enter {q} name:",
        "jugador": "Player",
        "enter_seguir": "ENTER to continue",
        "sieger": "SIEGER",
        "empate": "DRAW",
        "game_over": "GAME OVER",
        "puntaje": "Score",
        "tiempo": "Time",
        "oleada": "Wave",
        "arma": "Weapon",
        "fuerza": "Strength",
        "bosque": "FOREST",
        "puente": "BRIDGE",
        "e_zona": "E: switch zone",
        "mejores": "BEST SCORES",
        "otra_vez": "Press any key to play again",
        "esc_menu": "ESC to quit",
        "controles": "CONTROLS",
        "ctrl_j1": "Player 1 (green):  W A S D move    SPACE shoot",
        "ctrl_j2": "Player 2 (blue):   Arrows move    ENTER or RIGHT-CTRL shoot",
        "ctrl_uno": "Move: W A S D or Arrows      Shoot: SPACE",
        "mover_medio": "You can advance to the middle of the bridge",
        "ctrl_extra": "E: forest    P: pause    ESC: quit",
        "cuidado_borde": "Stay on the bridge or you will fall!",
        "caida": "{q} fell off the bridge!",
        "solo_sabados": "This game can only be played on SATURDAYS",
        "hoy_es": "Today is",
        "vuelve_sabado": "Come back next Saturday :)",
        "salir_esc": "Press ESC to quit",
        "papas_prueba": "(parents: type the password to test)",
        "recoge_manzanas": "Grab apples to refill hearts",
        "de_dia": "Sunrise",
        "de_noche": "Nightfall",
        "pausa": "PAUSE",
        "continuar": "P to continue",
        "cualquier_tecla": "Press a key to start",
    },
}


# ----------------------------------------------------------------------------
def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_col(c1, c2, t):
    return (int(lerp(c1[0], c2[0], t)),
            int(lerp(c1[1], c2[1], t)),
            int(lerp(c1[2], c2[2], t)))


OUTLINE = (26, 22, 28)

def elip(s, col, x, y, w, h, outline=OUTLINE):
    pygame.draw.ellipse(s, outline, (x - 2, y - 2, w + 4, h + 4))
    pygame.draw.ellipse(s, col, (x, y, w, h))

def rect_o(s, col, x, y, w, h, outline=OUTLINE, r=0):
    pygame.draw.rect(s, outline, (x - 2, y - 2, w + 4, h + 4), border_radius=r)
    pygame.draw.rect(s, col, (x, y, w, h), border_radius=r)

def poly_o(s, col, pts, outline=OUTLINE):
    pygame.draw.polygon(s, outline, pts)
    inner = [(x, y) for (x, y) in pts]
    pygame.draw.polygon(s, col, inner)


# ----------------------------------------------------------------------------
class Particula:
    def __init__(self, x, y, color, vel=None, vida=30, radio=3, grav=0.0):
        self.x, self.y = x, y
        ang = random.uniform(0, math.tau)
        sp = random.uniform(1, 4)
        self.vx = math.cos(ang) * sp if vel is None else vel[0]
        self.vy = math.sin(ang) * sp if vel is None else vel[1]
        self.color = color
        self.vida = vida
        self.vida_max = vida
        self.radio = radio
        self.grav = grav

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.grav
        self.vx *= 0.96
        self.vida -= 1

    def dibujar(self, surf):
        if self.vida <= 0:
            return
        a = clamp(self.vida / self.vida_max, 0, 1)
        r = max(1, int(self.radio * a))
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), r)

    @property
    def viva(self):
        return self.vida > 0


class Bala:
    def __init__(self, x, y, vx, vy, dano, color=AMARILLO, radio=5,
                 de_jugador=True, owner=0):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.dano = dano
        self.color = color
        self.radio = radio
        self.de_jugador = de_jugador
        self.owner = owner
        self.viva = True

    def update(self):
        self.x += self.vx
        self.y += self.vy
        if self.x < -20 or self.x > ANCHO + 20 or self.y < -20 or self.y > ALTO + 20:
            self.viva = False

    def rect(self):
        return pygame.Rect(int(self.x - self.radio), int(self.y - self.radio),
                           self.radio * 2, self.radio * 2)

    def dibujar(self, surf):
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.radio)
        pygame.draw.circle(surf, BLANCO, (int(self.x), int(self.y)), max(1, self.radio - 2))


# ----------------------------------------------------------------------------
# Tabla de animales: color, color de sombra, mult. de velocidad, mult. de vida,
# tamaño (w,h) y linea donde se detiene al avanzar.
ANIMALES = {
    "lobo":       {"col": (128, 130, 142), "col2": (92, 94, 108),  "vel": 1.20, "hp": 0.85, "w": 52, "h": 40, "stop": 560},
    "venado":     {"col": (176, 122, 74),  "col2": (138, 92, 54),  "vel": 1.05, "hp": 1.00, "w": 54, "h": 58, "stop": 560},
    "tortuga":    {"col": (86, 158, 92),   "col2": (54, 112, 66),  "vel": 0.42, "hp": 1.90, "w": 54, "h": 36, "stop": 520},
    "caiman":     {"col": (96, 128, 86),   "col2": (62, 92, 58),   "vel": 0.72, "hp": 1.50, "w": 66, "h": 30, "stop": 520},
    "okapi":      {"col": (96, 62, 56),    "col2": (64, 42, 40),   "vel": 1.00, "hp": 1.10, "w": 54, "h": 58, "stop": 560},
    "hipopotamo": {"col": (140, 118, 128), "col2": (98, 82, 96),   "vel": 0.60, "hp": 2.30, "w": 70, "h": 46, "stop": 500},
}
TIPOS_ANIMAL = list(ANIMALES.keys())


class Enemigo:
    def __init__(self, y, oleada):
        self.tipo = random.choice(TIPOS_ANIMAL)
        info = ANIMALES[self.tipo]
        self.info = info
        self.x = ANCHO - 60
        self.y = y
        self.w = info["w"]
        self.h = info["h"]
        self.oleada = oleada
        self.estado = "animal"
        self.temp_transf = 0
        self.tiempo_para_transf = random.randint(50, 130)
        self.vida_max = int((15 + oleada * 5) * info["hp"])
        self.vida = self.vida_max
        base = 0.42 + oleada * 0.045
        self.vel = (base + random.uniform(-0.05, 0.12)) * info["vel"]
        self.stop = info["stop"]
        self.arma = random.choice(["pistola", "espada"])
        self.cd_disparo = random.randint(80, 150)
        self.andar = random.random() * 10
        self.muerto = False

    def rect(self):
        return pygame.Rect(int(self.x - self.w / 2), int(self.y - self.h / 2), self.w, self.h)

    def _objetivo(self, jugadores):
        vivos = [j for j in jugadores if j.vivo and not getattr(j, "cayendo", False)]
        if not vivos:
            return None
        return min(vivos, key=lambda j: abs(j.y - self.y))

    def update(self, jugadores, balas_enemigas, particulas):
        self.andar += 0.2
        obj = self._objetivo(jugadores)
        limite = self.stop if self.arma == "pistola" else self.stop - 40
        if self.x > limite:
            self.x -= self.vel
        elif obj:
            if self.y < obj.y - 4:
                self.y += 0.6
            elif self.y > obj.y + 4:
                self.y -= 0.6

        if self.estado == "animal":
            self.temp_transf += 1
            if self.temp_transf >= self.tiempo_para_transf:
                self.estado = "transformando"
                self.temp_transf = 0
                for _ in range(16):
                    particulas.append(Particula(self.x, self.y, AZUL, vida=26, radio=4))
        elif self.estado == "transformando":
            self.temp_transf += 1
            if self.temp_transf >= 25:
                self.estado = "persona"
        elif self.estado == "persona":
            self.cd_disparo -= 1
            if self.cd_disparo <= 0:
                self.cd_disparo = random.randint(80, 160)
                if self.arma == "pistola":
                    balas_enemigas.append(
                        Bala(self.x - self.w / 2, self.y, -5.0, 0, 8,
                             color=ROJO_VIVO, radio=5, de_jugador=False))
                elif self.x < 540:
                    balas_enemigas.append(
                        Bala(self.x - self.w / 2, self.y, -7.0, 0, 11,
                             color=GRIS_CLARO, radio=7, de_jugador=False))

    def recibir_dano(self, dano, particulas):
        self.vida -= dano
        for _ in range(6):
            particulas.append(Particula(self.x - 10, self.y, ROJO, vida=18, radio=3))
        if self.vida <= 0 and not self.muerto:
            self.muerto = True
            return True
        return False

    # ------------------------------------------------------------------ dibujo
    def dibujar(self, surf):
        cx, cy = int(self.x), int(self.y)
        bob = int(math.sin(self.andar) * 3)
        if self.estado in ("animal", "transformando"):
            getattr(self, "_dib_" + self.tipo)(surf, cx, cy, bob)
            if self.estado == "transformando":
                # destello azul de la transformacion
                a = 120 if (self.temp_transf // 3) % 2 == 0 else 60
                capa = pygame.Surface((self.w + 30, self.h + 40), pygame.SRCALPHA)
                pygame.draw.ellipse(capa, (110, 170, 255, a),
                                    (0, 0, self.w + 30, self.h + 40))
                surf.blit(capa, (cx - (self.w + 30) // 2, cy - (self.h + 40) // 2))
        else:
            self._dib_persona(surf, cx, cy, bob)

        # barra de vida (encima de la cabeza, segun tamaño)
        w = 42
        vx = cx - w // 2
        vy = cy - self.h // 2 - 16
        pygame.draw.rect(surf, (30, 30, 30), (vx - 1, vy - 1, w + 2, 7))
        frac = clamp(self.vida / self.vida_max, 0, 1)
        col_v = VERDE if frac > 0.5 else (AMARILLO if frac > 0.25 else ROJO)
        pygame.draw.rect(surf, col_v, (vx, vy, int(w * frac), 5))

    def _patas(self, s, cx, cy, xs, top, alto, col, bob):
        """Dibuja patas que se mueven en fase alterna."""
        for i, dx in enumerate(xs):
            fase = bob if i % 2 == 0 else -bob
            rect_o(s, col, cx + dx, top + fase, 6, alto, r=2)

    # -- LOBO --------------------------------------------------------
    def _dib_lobo(self, s, cx, cy, bob):
        c, c2 = self.info["col"], self.info["col2"]
        self._patas(s, cx, cy, (-16, -6, 6, 14), cy + 6, 14, c2, bob)
        poly_o(s, c2, [(cx + 14, cy - 6), (cx + 30, cy - 16), (cx + 20, cy + 2)])  # cola
        elip(s, c, cx - 22, cy - 12 + bob, 42, 24)                                 # cuerpo
        elip(s, c2, cx - 22, cy - 2 + bob, 42, 12)                                 # panza sombra
        elip(s, c, cx - 32, cy - 16 + bob, 20, 18)                                 # cabeza
        poly_o(s, c, [(cx - 30, cy - 16 + bob), (cx - 26, cy - 28 + bob), (cx - 20, cy - 16 + bob)])
        poly_o(s, c, [(cx - 20, cy - 16 + bob), (cx - 15, cy - 27 + bob), (cx - 11, cy - 16 + bob)])
        poly_o(s, c2, [(cx - 34, cy - 6 + bob), (cx - 42, cy - 4 + bob), (cx - 33, cy - 1 + bob)])  # hocico
        pygame.draw.circle(s, ROJO_VIVO, (cx - 28, cy - 10 + bob), 2)

    # -- VENADO ------------------------------------------------------
    def _dib_venado(self, s, cx, cy, bob):
        c, c2 = self.info["col"], self.info["col2"]
        self._patas(s, cx, cy, (-14, -4, 8, 16), cy + 8, 20, c2, bob)
        elip(s, c, cx - 20, cy - 8 + bob, 40, 24)                                  # cuerpo
        poly_o(s, c, [(cx - 30, cy + 4 + bob), (cx - 18, cy + 4 + bob),
                      (cx - 26, cy - 22 + bob), (cx - 34, cy - 20 + bob)])         # cuello
        elip(s, c, cx - 40, cy - 30 + bob, 18, 14)                                 # cabeza
        # astas
        for hx in (-34, -28):
            pygame.draw.line(s, (238, 226, 200), (hx, cy - 28 + bob), (hx - 4, cy - 42 + bob), 3)
            pygame.draw.line(s, (238, 226, 200), (hx - 4, cy - 36 + bob), (hx - 10, cy - 40 + bob), 2)
            pygame.draw.line(s, (238, 226, 200), (hx - 3, cy - 40 + bob), (hx + 3, cy - 46 + bob), 2)
        poly_o(s, c2, [(cx - 40, cy - 26 + bob), (cx - 44, cy - 32 + bob), (cx - 36, cy - 30 + bob)])  # oreja
        # manchas blancas
        for (mx, my) in [(-8, -4), (2, 0), (10, -6)]:
            pygame.draw.circle(s, (232, 220, 200), (cx + mx, cy + my + bob), 2)
        pygame.draw.circle(s, (20, 16, 18), (cx - 36, cy - 25 + bob), 2)

    # -- TORTUGA (lenta) ---------------------------------------------
    def _dib_tortuga(self, s, cx, cy, bob):
        c, c2 = self.info["col"], self.info["col2"]
        self._patas(s, cx, cy, (-16, 10), cy + 8, 10, (150, 190, 120), bob)
        elip(s, (150, 190, 120), cx - 34, cy + 2, 16, 12)                          # cabeza
        pygame.draw.circle(s, (20, 16, 18), (cx - 30, cy + 5), 2)
        # caparazon con patron hexagonal
        pygame.draw.ellipse(s, OUTLINE, (cx - 26, cy - 20, 52, 34))
        pygame.draw.ellipse(s, c2, (cx - 24, cy - 18, 48, 30))
        pygame.draw.ellipse(s, c, (cx - 22, cy - 16, 44, 24))
        for (px, py) in [(-12, -6), (0, -8), (12, -6), (-6, 2), (7, 2)]:
            pts = [(cx + px, cy + py - 5), (cx + px + 6, cy + py - 2),
                   (cx + px + 6, cy + py + 3), (cx + px, cy + py + 6),
                   (cx + px - 6, cy + py + 3), (cx + px - 6, cy + py - 2)]
            pygame.draw.polygon(s, c2, pts, 2)

    # -- CAIMAN ------------------------------------------------------
    def _dib_caiman(self, s, cx, cy, bob):
        c, c2 = self.info["col"], self.info["col2"]
        self._patas(s, cx, cy, (-14, 12), cy + 5, 8, c2, bob)
        poly_o(s, c2, [(cx + 20, cy - 2), (cx + 40, cy + 2), (cx + 20, cy + 6)])   # cola
        elip(s, c, cx - 24, cy - 8, 52, 18)                                        # cuerpo
        # crestas dorsales
        for dx in range(-20, 22, 8):
            poly_o(s, c2, [(cx + dx, cy - 8), (cx + dx + 4, cy - 15), (cx + dx + 8, cy - 8)])
        # hocico largo con dientes
        poly_o(s, c, [(cx - 22, cy - 6), (cx - 46, cy - 2), (cx - 46, cy + 4), (cx - 22, cy + 6)])
        for dx in range(-44, -24, 5):
            pygame.draw.polygon(s, BLANCO, [(cx + dx, cy + 4), (cx + dx + 2, cy),
                                            (cx + dx + 4, cy + 4)])
        pygame.draw.circle(s, (240, 230, 60), (cx - 20, cy - 8), 3)
        pygame.draw.circle(s, (20, 16, 18), (cx - 20, cy - 8), 1)

    # -- OKAPI -------------------------------------------------------
    def _dib_okapi(self, s, cx, cy, bob):
        c, c2 = self.info["col"], self.info["col2"]
        # patas traseras con rayas blancas
        self._patas(s, cx, cy, (10, 16), cy + 8, 22, c2, bob)
        for lx in (10, 16):
            for k in range(3):
                pygame.draw.line(s, (235, 232, 225),
                                 (cx + lx, cy + 12 + k * 6), (cx + lx + 6, cy + 12 + k * 6), 2)
        self._patas(s, cx, cy, (-14, -6), cy + 8, 22, c2, bob)                     # patas delanteras
        elip(s, c, cx - 20, cy - 8 + bob, 40, 24)                                  # cuerpo
        poly_o(s, c, [(cx - 30, cy + 2 + bob), (cx - 18, cy + 2 + bob),
                      (cx - 24, cy - 24 + bob), (cx - 34, cy - 22 + bob)])         # cuello largo
        elip(s, c, cx - 42, cy - 32 + bob, 18, 13)                                 # cabeza
        poly_o(s, c2, [(cx - 40, cy - 30 + bob), (cx - 45, cy - 38 + bob), (cx - 36, cy - 33 + bob)])
        # ossiconos
        pygame.draw.line(s, c2, (cx - 34, cy - 32 + bob), (cx - 33, cy - 40 + bob), 2)
        pygame.draw.circle(s, (20, 16, 18), (cx - 38, cy - 28 + bob), 2)

    # -- HIPOPOTAMO --------------------------------------------------
    def _dib_hipopotamo(self, s, cx, cy, bob):
        c, c2 = self.info["col"], self.info["col2"]
        self._patas(s, cx, cy, (-18, -6, 8, 18), cy + 10, 12, c2, bob)
        poly_o(s, c2, [(cx + 24, cy - 4), (cx + 34, cy - 2), (cx + 24, cy + 4)])   # cola
        elip(s, c, cx - 26, cy - 14 + bob, 56, 34)                                 # cuerpo enorme
        elip(s, c2, cx - 26, cy + 2 + bob, 56, 16)                                 # panza sombra
        elip(s, c, cx - 44, cy - 6 + bob, 30, 26)                                  # cabeza grande
        # orejas
        pygame.draw.circle(s, c2, (cx - 40, cy - 16 + bob), 4)
        pygame.draw.circle(s, c2, (cx - 26, cy - 16 + bob), 4)
        # ojos y fosas nasales
        pygame.draw.circle(s, (20, 16, 18), (cx - 34, cy - 8 + bob), 2)
        pygame.draw.circle(s, (40, 30, 40), (cx - 44, cy + 2 + bob), 3)
        pygame.draw.circle(s, (40, 30, 40), (cx - 38, cy + 3 + bob), 3)
        pygame.draw.line(s, c2, (cx - 46, cy + 8 + bob), (cx - 30, cy + 9 + bob), 2)  # boca

    # -- PERSONA ARMADA ----------------------------------------------
    def _dib_persona(self, s, cx, cy, bob):
        piel = (232, 196, 156)
        ropa = (72, 84, 108) if self.arma == "pistola" else (110, 66, 66)
        ropa2 = lerp_col(ropa, (0, 0, 0), 0.35)
        rect_o(s, (52, 52, 62), cx - 8, cy + 4, 6, 18, r=2)
        rect_o(s, (52, 52, 62), cx + 3, cy + 4, 6, 18, r=2)
        rect_o(s, ropa, cx - 11, cy - 16 + bob, 22, 24, r=4)
        rect_o(s, ropa2, cx - 11, cy - 2 + bob, 22, 8, r=2)                        # cinturon/sombra
        pygame.draw.circle(s, OUTLINE, (cx, cy - 24 + int(bob)), 10)
        pygame.draw.circle(s, piel, (cx, cy - 24 + int(bob)), 8)
        pygame.draw.circle(s, (30, 24, 22), (cx - 3, cy - 25 + int(bob)), 2)       # ojo mirando izq
        if self.arma == "pistola":
            rect_o(s, (34, 34, 40), cx - 28, cy - 9 + bob, 20, 6, r=2)
            pygame.draw.circle(s, AMARILLO, (cx - 28, cy - 6 + int(bob)), 2)
        else:
            pygame.draw.line(s, OUTLINE, (cx - 6, cy - 4 + bob), (cx - 34, cy - 18 + bob), 6)
            pygame.draw.line(s, (220, 235, 255), (cx - 6, cy - 4 + bob), (cx - 34, cy - 18 + bob), 4)


class Alma:
    def __init__(self, x, y, arma):
        self.x, self.y = x, y
        self.vy = -3.0
        self.arma = arma
        self.vida = int(4 * FPS)                 # ~4 segundos en el puente
        self.viva = True
        self.t = random.random() * 10
        # queda apoyada sobre el puente para poder recogerla
        self.rest_y = clamp(y, FALL_TOP + 20, FALL_BOTTOM - 16)

    def update(self, jugadores=None):
        self.t += 0.15
        self.vida -= 1
        # rebota un poco y se asienta en el puente; luego se queda quieta
        self.y += self.vy
        self.vy += 0.25
        if self.y >= self.rest_y and self.vy > 0:
            self.y = self.rest_y
            self.vy = 0
        if self.vida <= 0:
            self.viva = False

    def rect(self):
        return pygame.Rect(int(self.x - 13), int(self.y - 13), 26, 26)

    def dibujar(self, surf):
        # parpadea el ultimo segundo antes de desaparecer
        if self.vida < FPS and (self.vida // 5) % 2 == 0:
            return
        cx, cy = int(self.x), int(self.y + math.sin(self.t) * 3)
        halo = AZUL if self.arma == "pistola" else (200, 120, 200)
        pygame.draw.circle(surf, (255, 255, 255, 60), (cx, cy), 13)
        pygame.draw.circle(surf, halo, (cx, cy), 11)
        pygame.draw.circle(surf, BLANCO, (cx, cy), 6)


class Manzana:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.viva = True

    def rect(self):
        return pygame.Rect(int(self.x - 14), int(self.y - 14), 28, 28)

    def dibujar(self, surf):
        cx, cy = int(self.x), int(self.y)
        pygame.draw.circle(surf, ROJO_VIVO, (cx, cy), 12)
        pygame.draw.circle(surf, (255, 130, 120), (cx - 4, cy - 4), 4)
        pygame.draw.rect(surf, MARRON, (cx - 1, cy - 16, 3, 6))
        pygame.draw.ellipse(surf, VERDE, (cx + 1, cy - 16, 10, 6))


# ----------------------------------------------------------------------------
class Jugador:
    def __init__(self, nombre, indice, controles, color):
        self.nombre = nombre or (f"P{indice + 1}")
        self.indice = indice
        self.controles = controles          # {"up","down","shoot"}
        self.color = color
        self.x = 120
        self.y = 366 if indice == 0 else 424
        self.vida = 5
        self.vida_max = 5
        self.arma = "pistola"
        self.nivel_arma = 1
        self.fuerza = 0
        self.score = 0
        self.cd = 0
        self.invulnerable = 0
        self.andar = random.random() * 5
        self.cayendo = False
        self.fall_vy = 0.0

    @property
    def vivo(self):
        return self.vida > 0

    def rect(self):
        return pygame.Rect(int(self.x - 18), int(self.y - 26), 36, 52)

    def stats_arma(self):
        if self.arma == "pistola":
            return 8 + self.nivel_arma * 3, max(8, 18 - self.nivel_arma * 2)
        return 16 + self.nivel_arma * 5, max(16, 30 - self.nivel_arma * 3)

    def disparar(self, balas, particulas):
        if self.cd > 0 or not self.vivo:
            return
        dano, cadencia = self.stats_arma()
        self.cd = cadencia
        px = self.x + 22
        if self.arma == "pistola":
            balas.append(Bala(px, self.y - 4, 10, 0, dano, color=AMARILLO,
                              radio=5, owner=self.indice))
            for _ in range(4):
                particulas.append(Particula(px + 6, self.y - 4, AMARILLO,
                                             vel=(random.uniform(2, 5), random.uniform(-1, 1)),
                                             vida=12, radio=3))
        else:
            for dy in (-6, 0, 6):
                balas.append(Bala(px, self.y - 4 + dy, 8, dy * 0.4, dano,
                                  color=(210, 230, 255), radio=8, owner=self.indice))
            for _ in range(8):
                particulas.append(Particula(px + 6, self.y - 4, (210, 230, 255),
                                             vida=14, radio=4))

    def dibujar(self, surf, fuente):
        if not self.vivo:
            # lápida sencilla
            cx, cy = int(self.x), int(self.y)
            pygame.draw.rect(surf, GRIS, (cx - 12, cy - 6, 24, 26), border_radius=8)
            self._nombre(surf, fuente, apagado=True)
            return
        if self.invulnerable > 0 and (self.invulnerable // 4) % 2 == 0:
            self._nombre(surf, fuente)
            return
        cx, cy = int(self.x), int(self.y)
        bob = math.sin(self.andar) * 2
        pygame.draw.rect(surf, (60, 50, 40), (cx - 9, cy + 8, 7, 16))
        pygame.draw.rect(surf, (60, 50, 40), (cx + 2, cy + 8, 7, 16))
        pygame.draw.rect(surf, self.color, (cx - 12, cy - 14 + bob, 24, 26))
        pygame.draw.rect(surf, MARRON, (cx - 16, cy - 10 + bob, 6, 18))
        pygame.draw.circle(surf, (225, 190, 150), (cx, cy - 22 + int(bob)), 9)
        pygame.draw.ellipse(surf, MARRON_OSC, (cx - 14, cy - 30 + bob, 28, 8))
        pygame.draw.rect(surf, MARRON_OSC, (cx - 8, cy - 36 + bob, 16, 8))
        if self.arma == "pistola":
            pygame.draw.rect(surf, (30, 30, 35), (cx + 10, cy - 6 + bob, 18, 6))
        else:
            pygame.draw.line(surf, (210, 230, 255), (cx + 8, cy - 2 + bob),
                             (cx + 34, cy - 16 + bob), 5)
        self._nombre(surf, fuente)

    def _nombre(self, surf, fuente, apagado=False):
        col = GRIS_CLARO if apagado else self.color
        txt = fuente.render(self.nombre, True, BLANCO)
        x = int(self.x) - txt.get_width() // 2
        y = int(self.y) - 62
        fondo = pygame.Surface((txt.get_width() + 10, txt.get_height() + 4), pygame.SRCALPHA)
        fondo.fill((0, 0, 0, 130))
        surf.blit(fondo, (x - 5, y - 2))
        pygame.draw.rect(surf, col, (x - 5, y - 2, txt.get_width() + 10, txt.get_height() + 4), 2)
        surf.blit(txt, (x, y))


# ----------------------------------------------------------------------------
def cargar_puntajes():
    try:
        with open(ARCHIVO_PUNTAJES, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def guardar_puntaje(nombre, score, modo):
    datos = cargar_puntajes()
    datos.append({
        "nombre": nombre,
        "score": score,
        "modo": modo,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
    })
    datos = sorted(datos, key=lambda d: d["score"], reverse=True)[:20]
    try:
        with open(ARCHIVO_PUNTAJES, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
    return datos


# ----------------------------------------------------------------------------
class Juego:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("El Puente de Leo")
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        self.reloj = pygame.time.Clock()
        self.fuente = pygame.font.SysFont("consolas", 20)
        self.fuente_p = pygame.font.SysFont("consolas", 16)
        self.fuente_g = pygame.font.SysFont("consolas", 46, bold=True)
        self.fuente_xg = pygame.font.SysFont("consolas", 72, bold=True)
        self.fuente_m = pygame.font.SysFont("consolas", 28, bold=True)
        self.idioma = "es"
        self.estrellas = [(random.randint(0, ANCHO), random.randint(0, 230),
                           random.random()) for _ in range(70)]

    def T(self, clave, **kw):
        s = IDIOMAS[self.idioma].get(clave, clave)
        return s.format(**kw) if kw else s

    # ------------------------------------------------------------------
    #  Ciclo dia / noche
    # ------------------------------------------------------------------
    def color_cielo(self, t):
        """t en [0,1]: 0 amanecer, 0.25 mediodia, 0.5 atardecer, 0.75 medianoche."""
        luz = 0.5 + 0.5 * math.cos(2 * math.pi * (t - 0.25))   # 1 dia, 0 noche
        dia_sup = (95, 155, 225)
        dia_inf = (170, 205, 225)
        noche_sup = (14, 16, 42)
        noche_inf = (30, 34, 66)
        # tinte naranja en amanecer/atardecer
        cerca_alba = max(0.0, 1 - min(abs(t - 0.0), abs(t - 0.5), abs(t - 1.0)) / 0.12)
        sup = lerp_col(noche_sup, dia_sup, luz)
        inf = lerp_col(noche_inf, dia_inf, luz)
        if cerca_alba > 0:
            inf = lerp_col(inf, (235, 140, 80), cerca_alba * 0.6)
            sup = lerp_col(sup, (200, 110, 90), cerca_alba * 0.3)
        return sup, inf, luz

    def dibujar_cielo(self, t):
        s = self.pantalla
        sup, inf, luz = self.color_cielo(t)
        h_cielo = 300
        for i in range(0, h_cielo, 3):
            c = lerp_col(sup, inf, i / h_cielo)
            pygame.draw.rect(s, c, (0, i, ANCHO, 3))

        # estrellas de noche
        if luz < 0.5:
            alpha = int((0.5 - luz) * 2 * 255)
            for (ex, ey, br) in self.estrellas:
                cc = int(200 * br)
                col = (cc, cc, min(255, cc + 40))
                r = 2 if br > 0.7 else 1
                capa = pygame.Surface((4, 4), pygame.SRCALPHA)
                pygame.draw.circle(capa, (*col, alpha), (2, 2), r)
                s.blit(capa, (ex, ey))

        # Sol (primera mitad) y Luna (segunda mitad) con arco
        horizonte = 250
        if t < 0.5:
            p = t / 0.5
            ax = int(lerp(60, ANCHO - 60, p))
            ay = int(horizonte - math.sin(p * math.pi) * 190)
            # halo
            halo = pygame.Surface((160, 160), pygame.SRCALPHA)
            pygame.draw.circle(halo, (255, 230, 150, 60), (80, 80), 70)
            s.blit(halo, (ax - 80, ay - 80))
            pygame.draw.circle(s, (255, 225, 120), (ax, ay), 30)
            pygame.draw.circle(s, (255, 245, 180), (ax, ay), 22)
        else:
            p = (t - 0.5) / 0.5
            ax = int(lerp(60, ANCHO - 60, p))
            ay = int(horizonte - math.sin(p * math.pi) * 190)
            halo = pygame.Surface((120, 120), pygame.SRCALPHA)
            pygame.draw.circle(halo, (200, 210, 255, 45), (60, 60), 52)
            s.blit(halo, (ax - 60, ay - 60))
            pygame.draw.circle(s, (225, 230, 245), (ax, ay), 24)
            pygame.draw.circle(s, sup, (ax + 9, ay - 6), 20)   # media luna

    def tinte_noche(self, t):
        _, _, luz = self.color_cielo(t)
        if luz < 0.55:
            oscuridad = int((0.55 - luz) * 2 * 120)
            capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
            capa.fill((10, 15, 45, oscuridad))
            self.pantalla.blit(capa, (0, 0))

    # ------------------------------------------------------------------
    #  Relieve / fondo del puente
    # ------------------------------------------------------------------
    def dibujar_relieve(self, luz):
        s = self.pantalla
        # Montañas lejanas (3 capas con profundidad)
        capas = [
            (200, lerp_col((60, 70, 95), (120, 130, 150), luz), 150),
            (235, lerp_col((45, 60, 75), (95, 120, 120), luz), 210),
            (255, lerp_col((30, 50, 45), (70, 100, 80), luz), 40),
        ]
        random.seed(99)
        for base_y, col, ancho_m in capas:
            puntos = [(0, base_y)]
            x = -40
            while x < ANCHO + 40:
                alto = random.randint(50, 130)
                puntos.append((x, base_y - alto))
                x += random.randint(ancho_m // 2, ancho_m)
            puntos.append((ANCHO + 40, base_y))
            puntos.append((ANCHO + 40, 300))
            puntos.append((0, 300))
            pygame.draw.polygon(s, col, puntos)
            # nieve en picos de la capa mas cercana
            if ancho_m == 40:
                for i in range(1, len(puntos) - 3):
                    px, py = puntos[i]
                    pygame.draw.polygon(s, lerp_col((150, 160, 175), (250, 250, 255), luz),
                                        [(px, py), (px - 12, py + 18), (px + 12, py + 18)])
        random.seed()

        # Bosque de fondo (silueta de arboles)
        col_bosque = lerp_col((16, 34, 24), (34, 74, 46), luz)
        for bx in range(-20, ANCHO + 20, 46):
            h = 70 + (bx * 13 % 60)
            pygame.draw.polygon(s, col_bosque,
                                [(bx, 262), (bx + 23, 262 - h), (bx + 46, 262)])
        pygame.draw.rect(s, lerp_col((22, 40, 28), (40, 70, 44), luz), (0, 258, ANCHO, 30))

        # Barranco / abismo: se rellena TODO desde debajo del bosque hasta abajo
        # (esto garantiza que la pantalla se repinte por completo y no queden rastros)
        gorge_top = 286
        col_alto = lerp_col((20, 30, 40), (55, 78, 100), luz)
        col_bajo = lerp_col((10, 14, 22), (26, 36, 52), luz)
        alto = ALTO - gorge_top
        for i in range(0, alto, 3):
            c = lerp_col(col_alto, col_bajo, i / alto)
            pygame.draw.rect(s, c, (0, gorge_top + i, ANCHO, 3))
        # bandas de niebla por debajo del puente
        for i in range(6):
            y = DECK_BOTTOM + 6 + i * 18
            c = lerp_col(col_bajo, (90, 110, 130), i / 6)
            capa = pygame.Surface((ANCHO, 16), pygame.SRCALPHA)
            capa.fill((*c, 70))
            s.blit(capa, (0, y))

    def dibujar_puente(self, luz):
        """Plataforma de tablones horizontal, con ancho real transitable.
        Los cables cuelgan por encima y las barandas marcan el borde."""
        s = self.pantalla
        col_tabla = lerp_col((78, 54, 32), (140, 96, 56), luz)
        col_tabla2 = lerp_col((64, 44, 26), (118, 80, 46), luz)
        col_cuerda = lerp_col((60, 42, 26), (150, 110, 65), luz)

        # 1) Cable superior colgante (catenaria) + tirantes verticales hasta la baranda
        cable = []
        for i in range(0, ANCHO + 1, 20):
            t = i / ANCHO
            sag = math.sin(t * math.pi) * 34
            cable.append((i, DECK_TOP - 74 + sag))
        pygame.draw.lines(s, col_cuerda, False, cable, 4)
        for (cx, cy) in cable[::1]:
            if int(cx) % 40 == 0:
                pygame.draw.line(s, col_cuerda, (cx, cy), (cx, DECK_TOP), 2)

        # 2) Superficie de tablones (la zona por la que se camina)
        pygame.draw.rect(s, col_tabla2, (0, DECK_TOP, ANCHO, DECK_BOTTOM - DECK_TOP))
        for i, x in enumerate(range(0, ANCHO, 24)):
            col = col_tabla if i % 2 == 0 else col_tabla2
            pygame.draw.rect(s, col, (x, DECK_TOP + 2, 22, DECK_BOTTOM - DECK_TOP - 4))
            pygame.draw.line(s, MARRON_OSC, (x + 22, DECK_TOP), (x + 22, DECK_BOTTOM), 2)
        # sombra en el borde inferior para dar volumen
        sombra = pygame.Surface((ANCHO, 16), pygame.SRCALPHA)
        sombra.fill((0, 0, 0, 90))
        s.blit(sombra, (0, DECK_BOTTOM - 16))

        # 3) Barandas (cuerdas gruesas en el borde cercano y lejano)
        pygame.draw.line(s, col_cuerda, (0, DECK_TOP + 2), (ANCHO, DECK_TOP + 2), 5)
        pygame.draw.line(s, col_cuerda, (0, DECK_BOTTOM - 3), (ANCHO, DECK_BOTTOM - 3), 6)
        # postes de la baranda lejana
        for x in range(20, ANCHO, 90):
            pygame.draw.line(s, col_cuerda, (x, DECK_TOP + 2), (x, DECK_TOP - 16), 3)

        # 4) Plataformas de tierra firme en los extremos
        col_plat = lerp_col((26, 58, 32), (46, 98, 52), luz)
        for px in (0, ANCHO - 64):
            pygame.draw.rect(s, col_plat, (px, DECK_TOP - 6, 64, DECK_BOTTOM - DECK_TOP + 20))
            for gx in range(6, 60, 12):
                pygame.draw.line(s, lerp_col((20, 45, 26), (60, 120, 66), luz),
                                 (px + gx, DECK_TOP - 6), (px + gx - 3, DECK_TOP - 16), 3)

    def dibujar_fondo_bosque(self, t):
        s = self.pantalla
        _, _, luz = self.color_cielo(t)
        s.fill(lerp_col((12, 30, 20), (24, 60, 38), luz))
        pygame.draw.rect(s, lerp_col((18, 40, 26), (34, 74, 46), luz), (0, 120, ANCHO, ALTO - 120))
        random.seed(7)
        for _ in range(16):
            x = random.randint(20, ANCHO - 20)
            y = random.randint(150, ALTO - 40)
            r = random.randint(20, 42)
            pygame.draw.rect(s, MARRON_OSC, (x - 5, y, 10, 26))
            pygame.draw.circle(s, lerp_col((20, 55, 32), (40, 95, 55), luz), (x, y - 6), r)
            pygame.draw.circle(s, lerp_col((28, 68, 40), (52, 115, 66), luz), (x - 6, y - 12), r - 8)
        random.seed()
        if luz > 0.4:
            luzs = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
            for i in range(4):
                x = 120 + i * 230
                pygame.draw.polygon(luzs, (255, 255, 200, int(22 * luz)),
                                    [(x, 100), (x + 60, 100), (x + 160, ALTO), (x + 40, ALTO)])
            s.blit(luzs, (0, 0))

    # ==================================================================
    #  Pantallas de menu
    # ==================================================================
    def _fondo_menu(self):
        self.dibujar_cielo(0.18)
        self.dibujar_relieve(0.9)
        self.dibujar_puente(0.9)
        capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        capa.fill((0, 0, 0, 120))
        self.pantalla.blit(capa, (0, 0))

    def _texto_centro(self, txt, y, fuente, col=BLANCO):
        surf = fuente.render(txt, True, col)
        self.pantalla.blit(surf, (ANCHO // 2 - surf.get_width() // 2, y))
        return surf

    def elegir_idioma(self):
        opciones = ["es", "de", "en"]
        sel = 0
        while True:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    if ev.key in (pygame.K_UP, pygame.K_w, pygame.K_LEFT):
                        sel = (sel - 1) % 3
                    if ev.key in (pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT):
                        sel = (sel + 1) % 3
                    if ev.key in (pygame.K_1, pygame.K_KP1): sel = 0
                    if ev.key in (pygame.K_2, pygame.K_KP2): sel = 1
                    if ev.key in (pygame.K_3, pygame.K_KP3): sel = 2
                    if ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                        self.idioma = opciones[sel]
                        return
            self._fondo_menu()
            self._texto_centro("EL PUENTE DE LEO", 90, self.fuente_g, AMARILLO)
            self._texto_centro("Sprache / Idioma / Language", 175, self.fuente_m)
            for i, cod in enumerate(opciones):
                col = AMARILLO if i == sel else BLANCO
                pre = "> " if i == sel else "   "
                self._texto_centro(f"{pre}{i+1}. {IDIOMAS[cod]['nombre_idioma']}",
                                   250 + i * 46, self.fuente_m, col)
            self._texto_centro("↑/↓ + ENTER", 440, self.fuente)
            pygame.display.flip()
            self.reloj.tick(FPS)

    def elegir_modo(self):
        sel = 0
        while True:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    if ev.key in (pygame.K_UP, pygame.K_w, pygame.K_LEFT,
                                  pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT):
                        sel = 1 - sel
                    if ev.key in (pygame.K_1, pygame.K_KP1): sel = 0
                    if ev.key in (pygame.K_2, pygame.K_KP2): sel = 1
                    if ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                        return 1 if sel == 0 else 2
            self._fondo_menu()
            self._texto_centro(self.T("titulo"), 90, self.fuente_g, AMARILLO)
            self._texto_centro(self.T("elige_modo"), 190, self.fuente_m)
            op = [self.T("un_jugador"), self.T("dos_jugadores")]
            for i, o in enumerate(op):
                col = AMARILLO if i == sel else BLANCO
                pre = "> " if i == sel else "   "
                self._texto_centro(f"{pre}{o}", 270 + i * 50, self.fuente_m, col)
            self._texto_centro(self.T("enter_seguir"), 420, self.fuente)
            pygame.display.flip()
            self.reloj.tick(FPS)

    def pedir_nombre(self, q_num, total):
        nombre = ""
        etiqueta = self.T("jugador") + " " + str(q_num) if total == 2 else self.T("jugador")
        while True:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    if ev.key == pygame.K_RETURN or ev.key == pygame.K_KP_ENTER:
                        return nombre.strip() or etiqueta
                    if ev.key == pygame.K_BACKSPACE:
                        nombre = nombre[:-1]
                    elif ev.unicode and ev.unicode.isprintable() and len(nombre) < 12:
                        nombre += ev.unicode
            self._fondo_menu()
            self._texto_centro(self.T("titulo"), 90, self.fuente_g, AMARILLO)
            self._texto_centro(self.T("escribe_nombre", q=etiqueta), 210, self.fuente_m)
            caja = pygame.Rect(ANCHO // 2 - 200, 280, 400, 56)
            col_p = VERDE_P1 if q_num == 1 else AZUL_P2
            pygame.draw.rect(self.pantalla, (20, 24, 30), caja, border_radius=8)
            pygame.draw.rect(self.pantalla, col_p, caja, 3, border_radius=8)
            cursor = "_" if (pygame.time.get_ticks() // 400) % 2 == 0 else " "
            self._texto_centro(nombre + cursor, 292, self.fuente_m, BLANCO)
            self._texto_centro(self.T("enter_seguir"), 380, self.fuente)
            pygame.display.flip()
            self.reloj.tick(FPS)

    def pantalla_instrucciones(self, modo):
        while True:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    return
            self._fondo_menu()
            self._texto_centro(self.T("controles"), 70, self.fuente_g, AMARILLO)
            if modo == 1:
                self._texto_centro(self.T("ctrl_uno"), 200, self.fuente_m, VERDE_P1)
            else:
                self._texto_centro(self.T("ctrl_j1"), 190, self.fuente, VERDE_P1)
                self._texto_centro(self.T("ctrl_j2"), 235, self.fuente, AZUL_P2)
            self._texto_centro(self.T("mover_medio"), 315, self.fuente)
            self._texto_centro(self.T("cuidado_borde"), 350, self.fuente, ROJO_VIVO)
            self._texto_centro(self.T("recoge_manzanas"), 385, self.fuente)
            self._texto_centro(self.T("ctrl_extra"), 415, self.fuente, GRIS_CLARO)
            # mini leyenda de animales
            self._texto_centro("lobo · venado · tortuga · caiman · okapi · hipopotamo",
                               455, self.fuente_p, (200, 180, 120))
            self._texto_centro(self.T("cualquier_tecla"), 520, self.fuente_m, BLANCO)
            pygame.display.flip()
            self.reloj.tick(FPS)

    # ==================================================================
    #  Partida
    # ==================================================================
    def iniciar_partida(self, modo):
        self.modo = modo
        self.jugadores = []
        # 1 jugador: puede usar WASD y flechas indistintamente
        ctrl1 = {"up": (pygame.K_w, pygame.K_UP), "down": (pygame.K_s, pygame.K_DOWN),
                 "left": (pygame.K_a, pygame.K_LEFT), "right": (pygame.K_d, pygame.K_RIGHT),
                 "shoot": (pygame.K_SPACE,)}
        self.jugadores.append(Jugador(self.nombres[0], 0, ctrl1, VERDE_P1))
        if modo == 2:
            # 2 jugadores: J1 = WASD + ESPACIO ; J2 = flechas + ENTER/CTRL-DER
            self.jugadores[0].controles = {
                "up": (pygame.K_w,), "down": (pygame.K_s,),
                "left": (pygame.K_a,), "right": (pygame.K_d,),
                "shoot": (pygame.K_SPACE,)}
            ctrl2 = {
                "up": (pygame.K_UP,), "down": (pygame.K_DOWN,),
                "left": (pygame.K_LEFT,), "right": (pygame.K_RIGHT,),
                "shoot": (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_RCTRL,
                          pygame.K_RSHIFT, pygame.K_KP0)}
            self.jugadores.append(Jugador(self.nombres[1], 1, ctrl2, AZUL_P2))
        self.enemigos = []
        self.balas = []
        self.balas_enemigas = []
        self.particulas = []
        self.almas = []
        self.manzanas = []
        self.escena = "puente"
        self.oleada = 1
        self.enemigos_restantes = 4
        self.spawn_cd = 60
        self.entre_oleadas = 0
        self.mensaje = ""
        self.mensaje_t = 0
        self.pausa = False
        self.inicio_ticks = pygame.time.get_ticks()
        self.tiempo_restante = DURACION
        self.terminado = False
        self.flash(self.T("oleada") + " 1")

    def flash(self, texto, t=120):
        self.mensaje = texto
        self.mensaje_t = t

    def gen_manzanas(self):
        self.manzanas = [Manzana(random.randint(120, ANCHO - 120),
                                 random.randint(160, ALTO - 120)) for _ in range(6)]

    def spawn_enemigo(self):
        self.enemigos.append(Enemigo(random.randint(ENEMY_MIN_Y, ENEMY_MAX_Y), self.oleada))

    # -----------------------------------------------------------------
    def update_puente(self, teclas):
        for j in self.jugadores:
            if not j.vivo:
                continue
            # cayendo al abismo: no responde a los controles, solo cae
            if j.cayendo:
                j.fall_vy += 0.6
                j.y += j.fall_vy
                j.x -= 0.4
                if random.random() < 0.5:
                    self.particulas.append(Particula(j.x, j.y, (120, 140, 170),
                                                     vida=20, radio=3))
                if j.y > ALTO + 80:
                    j.vida = 0     # se perdio: fin para este jugador
                continue

            j.andar += 0.25
            vel = 4.5
            if any(teclas[k] for k in j.controles["up"]):
                j.y -= vel
            if any(teclas[k] for k in j.controles["down"]):
                j.y += vel
            if any(teclas[k] for k in j.controles["left"]):
                j.x -= vel
            if any(teclas[k] for k in j.controles["right"]):
                j.x += vel
            j.x = clamp(j.x, PLAYER_X_MIN, PLAYER_X_MAX)
            # si se sale del puente por arriba o por abajo -> se cae y pierde
            if j.y < FALL_TOP or j.y > FALL_BOTTOM:
                j.cayendo = True
                j.fall_vy = 1.5
                self.flash(self.T("caida", q=j.nombre))
                for _ in range(14):
                    self.particulas.append(Particula(j.x, j.y, (150, 170, 200),
                                                     vida=26, radio=4, grav=0.2))
                continue
            if j.cd > 0:
                j.cd -= 1
            if j.invulnerable > 0:
                j.invulnerable -= 1
            if any(teclas[k] for k in j.controles["shoot"]):
                j.disparar(self.balas, self.particulas)

        # oleadas
        if self.entre_oleadas > 0:
            self.entre_oleadas -= 1
            if self.entre_oleadas == 0:
                self.oleada += 1
                self.enemigos_restantes = 3 + self.oleada
                self.flash(f"{self.T('oleada')} {self.oleada}")
        else:
            if self.enemigos_restantes > 0:
                self.spawn_cd -= 1
                if self.spawn_cd <= 0 and len(self.enemigos) < 5:
                    self.spawn_enemigo()
                    self.enemigos_restantes -= 1
                    self.spawn_cd = random.randint(70, 130)
            elif not self.enemigos:
                self.entre_oleadas = 130

        for e in self.enemigos:
            e.update(self.jugadores, self.balas_enemigas, self.particulas)

        for b in self.balas:
            b.update()
        for b in self.balas:
            if not b.viva:
                continue
            br = b.rect()
            for e in self.enemigos:
                if e.muerto:
                    continue
                if br.colliderect(e.rect()):
                    murio = e.recibir_dano(b.dano, self.particulas)
                    b.viva = False
                    if murio:
                        self.matar_enemigo(e, b.owner)
                    break

        for b in self.balas_enemigas:
            b.update()
        for b in self.balas_enemigas:
            if not b.viva:
                continue
            for j in self.jugadores:
                if j.vivo and not j.cayendo and j.rect().colliderect(b.rect()):
                    b.viva = False
                    self.danar_jugador(j, 1)
                    break

        for e in self.enemigos:
            if e.estado == "persona" and not e.muerto:
                er = e.rect()
                for j in self.jugadores:
                    if j.vivo and not j.cayendo and j.invulnerable == 0 and er.colliderect(j.rect()):
                        self.danar_jugador(j, 1)

        for a in self.almas:
            a.update(self.jugadores)
            if not a.viva:
                continue
            for j in self.jugadores:
                if j.vivo and not j.cayendo and a.rect().colliderect(j.rect()):
                    a.viva = False
                    self.recoger_alma(a, j)
                    break

        self.enemigos = [e for e in self.enemigos if not e.muerto]
        self.balas = [b for b in self.balas if b.viva]
        self.balas_enemigas = [b for b in self.balas_enemigas if b.viva]
        self.almas = [a for a in self.almas if a.viva]

    def matar_enemigo(self, e, owner):
        if 0 <= owner < len(self.jugadores):
            self.jugadores[owner].score += 10 + self.oleada
        for _ in range(20):
            self.particulas.append(
                Particula(e.x, e.y, random.choice([ROJO, AZUL, AMARILLO]),
                          vida=random.randint(20, 40), radio=4, grav=0.15))
        self.almas.append(Alma(e.x, e.y, e.arma))

    def recoger_alma(self, a, j):
        j.fuerza += 1
        j.score += 5
        if j.fuerza % 3 == 0:
            j.nivel_arma = min(6, j.nivel_arma + 1)
        if a.arma != j.arma and random.random() < 0.5:
            j.arma = a.arma
        for _ in range(10):
            self.particulas.append(Particula(j.x, j.y, AZUL, vida=25, radio=4))

    def danar_jugador(self, j, cant):
        if j.invulnerable > 0 or not j.vivo:
            return
        j.vida -= cant
        j.invulnerable = 60
        for _ in range(16):
            self.particulas.append(Particula(j.x, j.y, ROJO, vida=25, radio=4, grav=0.1))
        if j.vida < 0:
            j.vida = 0

    # -----------------------------------------------------------------
    def update_bosque(self, teclas):
        vel = 4.5
        for j in self.jugadores:
            if not j.vivo:
                continue
            j.andar += 0.25
            if any(teclas[k] for k in j.controles["up"]):
                j.y -= vel
            if any(teclas[k] for k in j.controles["down"]):
                j.y += vel
            if any(teclas[k] for k in j.controles["left"]):
                j.x -= vel
            if any(teclas[k] for k in j.controles["right"]):
                j.x += vel
            j.x = clamp(j.x, 40, ANCHO - 40)
            j.y = clamp(j.y, 120, ALTO - 60)
            if j.invulnerable > 0:
                j.invulnerable -= 1

        for m in self.manzanas:
            if not m.viva:
                continue
            for j in self.jugadores:
                if j.vivo and j.rect().colliderect(m.rect()):
                    m.viva = False
                    if j.vida < j.vida_max:
                        j.vida += 1
                        self.flash(self.T("recoge_manzanas"))
                    else:
                        j.score += 15
                    break
        self.manzanas = [m for m in self.manzanas if m.viva]

    def cambiar_escena(self):
        if self.escena == "puente":
            self.escena = "bosque"
            for i, j in enumerate(self.jugadores):
                j.x = ANCHO // 2 + (-80 if i == 0 else 80)
                j.y = ALTO // 2
            self.gen_manzanas()
            self.flash(self.T("recoge_manzanas"))
        else:
            self.escena = "puente"
            for j in self.jugadores:
                j.x = 120
            self.jugadores[0].y = 366
            if len(self.jugadores) > 1:
                self.jugadores[1].y = 424
            self.flash(self.T("puente"))

    # -----------------------------------------------------------------
    def dibujar_partida(self, t):
        s = self.pantalla
        if self.escena == "puente":
            self.dibujar_cielo(t)
            _, _, luz = self.color_cielo(t)
            self.dibujar_relieve(luz)
            for a in self.almas:
                a.dibujar(s)
            self.dibujar_puente(luz)
            for e in self.enemigos:
                e.dibujar(s)
            for b in self.balas:
                b.dibujar(s)
            for b in self.balas_enemigas:
                b.dibujar(s)
            for j in self.jugadores:
                j.dibujar(s, self.fuente_p)
        else:
            self.dibujar_fondo_bosque(t)
            for m in self.manzanas:
                m.dibujar(s)
            for j in self.jugadores:
                j.dibujar(s, self.fuente_p)
        for p in self.particulas:
            p.dibujar(s)
        self.tinte_noche(t)
        self.dibujar_hud(t)

    def dibujar_corazon(self, s, cx, cy, col):
        pygame.draw.circle(s, col, (cx - 5, cy - 3), 6)
        pygame.draw.circle(s, col, (cx + 5, cy - 3), 6)
        pygame.draw.polygon(s, col, [(cx - 10, cy - 1), (cx + 10, cy - 1), (cx, cy + 11)])

    def dibujar_hud(self, t):
        s = self.pantalla
        # Panel superior izquierdo: cada jugador
        for idx, j in enumerate(self.jugadores):
            base_y = 18 + idx * 66
            fondo = pygame.Surface((330, 60), pygame.SRCALPHA)
            fondo.fill((0, 0, 0, 110))
            s.blit(fondo, (12, base_y - 6))
            nombre = self.fuente.render(j.nombre, True, j.color)
            s.blit(nombre, (20, base_y - 4))
            for i in range(j.vida_max):
                col = ROJO_VIVO if i < j.vida else (60, 40, 40)
                self.dibujar_corazon(s, 24 + nombre.get_width() + 24 + i * 26, base_y + 6, col)
            info = self.fuente_p.render(
                f"{self.T('puntaje')}: {j.score}   {self.T('arma')}: {j.arma[:4].upper()} Nv{j.nivel_arma}   {self.T('fuerza')}: {j.fuerza}",
                True, BLANCO)
            s.blit(info, (20, base_y + 24))

        # Tiempo (grande, centro superior) y oleada / zona (derecha)
        mm = int(self.tiempo_restante) // 60
        ss = int(self.tiempo_restante) % 60
        col_t = BLANCO if self.tiempo_restante > 30 else ROJO_VIVO
        tt = self.fuente_m.render(f"{self.T('tiempo')} {mm}:{ss:02d}", True, col_t)
        s.blit(tt, (ANCHO // 2 - tt.get_width() // 2, 14))
        fase = self.T("de_dia") if t < 0.5 else self.T("de_noche")
        ft = self.fuente_p.render(fase, True, AMARILLO)
        s.blit(ft, (ANCHO // 2 - ft.get_width() // 2, 46))

        ol = self.fuente_p.render(f"{self.T('oleada')}: {self.oleada}", True, AMARILLO)
        s.blit(ol, (ANCHO - ol.get_width() - 16, 18))
        modo = self.T("bosque") if self.escena == "bosque" else self.T("puente")
        zt = self.fuente_p.render(f"[{modo}]  {self.T('e_zona')}", True, GRIS_CLARO)
        s.blit(zt, (ANCHO - zt.get_width() - 16, 40))

        if self.mensaje_t > 0:
            self.mensaje_t -= 1
            surf = self.fuente_m.render(self.mensaje, True, BLANCO)
            bg = pygame.Rect(0, 0, surf.get_width() + 30, surf.get_height() + 14)
            bg.center = (ANCHO // 2, 110)
            fondo = pygame.Surface((bg.width, bg.height), pygame.SRCALPHA)
            fondo.fill((0, 0, 0, 150))
            s.blit(fondo, bg.topleft)
            s.blit(surf, (bg.centerx - surf.get_width() // 2, bg.centery - surf.get_height() // 2))

        if self.pausa:
            capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
            capa.fill((0, 0, 0, 150))
            s.blit(capa, (0, 0))
            self._texto_centro(self.T("pausa"), ALTO // 2 - 40, self.fuente_g, AMARILLO)
            self._texto_centro(self.T("continuar"), ALTO // 2 + 30, self.fuente)

    # -----------------------------------------------------------------
    def bucle_juego(self):
        while not self.terminado:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    if ev.key == pygame.K_p:
                        self.pausa = not self.pausa
                    if ev.key == pygame.K_e and not self.pausa \
                            and not any(getattr(j, "cayendo", False) for j in self.jugadores):
                        self.cambiar_escena()

            teclas = pygame.key.get_pressed()
            if not self.pausa:
                # tiempo
                elapsed = (pygame.time.get_ticks() - self.inicio_ticks) / 1000.0
                self.tiempo_restante = max(0, DURACION - elapsed)
                t_dia = clamp(elapsed / DURACION, 0, 1)

                if self.escena == "puente":
                    self.update_puente(teclas)
                else:
                    self.update_bosque(teclas)
                for p in self.particulas:
                    p.update()
                self.particulas = [p for p in self.particulas if p.viva]

                # condiciones de fin
                if self.tiempo_restante <= 0:
                    self.terminado = True
                if not any(j.vivo for j in self.jugadores):
                    self.terminado = True
            else:
                t_dia = clamp((pygame.time.get_ticks() - self.inicio_ticks) / 1000.0 / DURACION, 0, 1)

            self.dibujar_partida(t_dia)
            pygame.display.flip()
            self.reloj.tick(FPS)

    # -----------------------------------------------------------------
    def pantalla_fin(self):
        # determinar ganador
        if self.modo == 2:
            j0, j1 = self.jugadores
            if j0.score == j1.score:
                ganador = None
            else:
                ganador = j0 if j0.score > j1.score else j1
        else:
            ganador = self.jugadores[0] if self.jugadores[0].vivo else None
            # en 1 jugador siempre celebramos su nombre si tiene puntos y sobrevive;
            # si murió mostramos GAME OVER pero igual guardamos el puntaje.

        # guardar puntajes
        for j in self.jugadores:
            self.mejores = guardar_puntaje(j.nombre, j.score,
                                           "1P" if self.modo == 1 else "2P")

        confeti = []
        while True:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    return  # cualquier tecla -> volver al menu

            self.dibujar_cielo(0.75)
            self.dibujar_relieve(0.5)
            self.dibujar_puente(0.5)
            self.tinte_noche(0.75)
            capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
            capa.fill((0, 0, 0, 150))
            self.pantalla.blit(capa, (0, 0))

            # confeti para celebrar (bueno para un niño)
            if ganador and len(confeti) < 60 and random.random() < 0.5:
                confeti.append(Particula(random.randint(0, ANCHO), -10,
                                         random.choice([AMARILLO, ROJO_VIVO, VERDE, AZUL, BLANCO]),
                                         vel=(random.uniform(-1, 1), random.uniform(2, 5)),
                                         vida=140, radio=6, grav=0.05))
            for c in confeti:
                c.update(); c.dibujar(self.pantalla)
            confeti = [c for c in confeti if c.viva]

            if ganador is not None:
                self._texto_centro(self.T("sieger"), 130, self.fuente_xg, AMARILLO)
                self._texto_centro(ganador.nombre, 215, self.fuente_xg, ganador.color)
                self._texto_centro(f"{self.T('puntaje')}: {ganador.score}", 300, self.fuente_m)
            elif self.modo == 2:
                self._texto_centro(self.T("empate"), 150, self.fuente_xg, BLANCO)
                self._texto_centro(f"{self.jugadores[0].nombre}: {self.jugadores[0].score}   "
                                   f"{self.jugadores[1].nombre}: {self.jugadores[1].score}",
                                   250, self.fuente_m)
            else:
                self._texto_centro(self.T("game_over"), 150, self.fuente_xg, ROJO_VIVO)
                self._texto_centro(f"{self.jugadores[0].nombre}: {self.jugadores[0].score}",
                                   250, self.fuente_m)

            # mejores puntajes
            self._texto_centro(self.T("mejores"), 340, self.fuente, AMARILLO)
            for i, d in enumerate(self.mejores[:5]):
                linea = f"{i+1}. {d['nombre'][:12]:<12}  {d['score']:>5}   ({d['modo']})"
                self._texto_centro(linea, 372 + i * 26, self.fuente_p)

            self._texto_centro(self.T("otra_vez"), 528, self.fuente)
            self._texto_centro(self.T("esc_menu"), 558, self.fuente_p, GRIS_CLARO)
            pygame.display.flip()
            self.reloj.tick(FPS)

    # -----------------------------------------------------------------
    def dia_permitido(self):
        """Se puede jugar los sabados Y tambien el 23 de setiembre."""
        if IGNORAR_RESTRICCION_DIA:
            return True
        hoy = datetime.now()
        if hoy.month == 9 and hoy.day == 23:
            return True
        return hoy.weekday() == 5   # 5 = sabado (lunes=0)

    def pantalla_bloqueada(self):
        hoy = datetime.now()
        dia = DIAS_SEMANA[self.idioma][hoy.weekday()]
        fecha = hoy.strftime("%d/%m/%Y")
        clave = ""                         # lo que van escribiendo los papas
        while True:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        pygame.quit(); sys.exit()
                    elif ev.key == pygame.K_BACKSPACE:
                        clave = clave[:-1]
                    elif ev.unicode and ev.unicode.isalpha():
                        clave = (clave + ev.unicode.lower())[-12:]
                        if "panaka" in clave:
                            return True     # contraseña correcta: desbloqueo
            self._fondo_menu()
            self._texto_centro(self.T("titulo"), 90, self.fuente_g, AMARILLO)
            # candado dibujado
            pygame.draw.rect(self.pantalla, GRIS_CLARO, (ANCHO // 2 - 26, 210, 52, 42), border_radius=6)
            pygame.draw.arc(self.pantalla, GRIS_CLARO, (ANCHO // 2 - 18, 180, 36, 50), 0, math.pi, 7)
            pygame.draw.circle(self.pantalla, (40, 40, 40), (ANCHO // 2, 228), 6)
            self._texto_centro(self.T("solo_sabados"), 285, self.fuente_m, BLANCO)
            self._texto_centro(f"{self.T('hoy_es')} {dia} ({fecha})", 335, self.fuente, ROJO_VIVO)
            self._texto_centro(self.T("vuelve_sabado"), 385, self.fuente_m, VERDE_P1)
            self._texto_centro(self.T("salir_esc"), 445, self.fuente, GRIS_CLARO)
            self._texto_centro(self.T("papas_prueba"), 505, self.fuente_p, (90, 95, 105))
            # campo de contraseña (puntitos)
            if clave:
                self._texto_centro("•" * len(clave), 535, self.fuente_m, AMARILLO)
            pygame.display.flip()
            self.reloj.tick(FPS)

    def run(self):
        self.elegir_idioma()
        if not self.dia_permitido():
            # se queda en la pantalla de bloqueo salvo que un adulto pulse F12
            if not self.pantalla_bloqueada():
                return
        while True:
            modo = self.elegir_modo()
            self.nombres = []
            for n in range(1, modo + 1):
                self.nombres.append(self.pedir_nombre(n, modo))
            self.pantalla_instrucciones(modo)
            self.iniciar_partida(modo)
            self.bucle_juego()
            self.pantalla_fin()


if __name__ == "__main__":
    Juego().run()
