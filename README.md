# El Puente de Leo 🌉

Un juego de acción 2D hecho en Python con **pygame**. Un explorador (o dos) defiende un
puente colgante: los animales del otro extremo se transforman en personas armadas y avanzan.
Dispárales para derrotarlos, recoge su **alma** (fuerza) y su **arma**, y ve al **bosque** por
manzanas que te devuelvan los corazones. Pensado para jugar en partidas cortas (5 minutos).

> Disponible en **español**, **alemán** e **inglés**.

![Captura del juego](docs/captura.png)

## 🎮 Cómo jugar

| | Mover | Disparar |
|---|---|---|
| **1 jugador** | W A S D o flechas | ESPACIO |
| **Jugador 1** (verde) | W A S D | ESPACIO |
| **Jugador 2** (azul) | Flechas | ENTER (o Ctrl derecho) |

Otras teclas: **E** cambiar entre puente y bosque · **P** pausa · **ESC** salir.

### Reglas
- Avanza hasta el **60% del puente** para recoger las almas (duran ~4 segundos).
- **No te salgas del puente**: si cruzas el borde, te caes al abismo y pierdes.
- Cada partida dura **5 minutos** y transcurre un ciclo **día → noche** (sale el sol y la luna).
- Gana quien tenga **más puntos** al terminar (pantalla de "SIEGER" con el nombre del ganador).
- Los puntajes se guardan en `puntajes.json`.

### Animales
Lobo · venado · tortuga (lenta y resistente) · caimán · okapi · hipopótamo (enorme).

## ▶️ Ejecutar desde el código

Requiere **Python 3.10+**.

```bash
pip install pygame-ce
python explorador_puente.py
```

## 📦 Crear el ejecutable (.exe) para Windows

```bash
pip install pyinstaller
python -m PyInstaller --onefile --windowed --name "ElPuenteDeLeo" --clean explorador_puente.py
```

El ejecutable final queda en la carpeta `dist/`.

## 🗓️ Nota sobre los días de juego

El juego solo se puede jugar los **sábados** y el **23 de setiembre**. Cualquier otro día
aparece una pantalla de bloqueo. (Hay una contraseña para que los adultos puedan probarlo
cualquier día.)

## 📄 Licencia

Proyecto personal de uso libre.
