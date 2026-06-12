import pygame
import sys

pygame.init()

TAMANO_CASILLA = 40
FILAS, COLUMNAS = 10, 10
MARGEN = 10

ANCHO_PANTALLA = (COLUMNAS * TAMANO_CASILLA) + (MARGEN * 2)
ALTO_PANTALLA = (FILAS * TAMANO_CASILLA) + MARGEN + 100

PANTALLA = pygame.display.set_mode((ANCHO_PANTALLA, ALTO_PANTALLA))
pygame.display.set_caption("BatallaNaval")

COLOR_AGUA = (0, 0, 255)
COLOR_BARCO = (128, 128, 128)
COLOR_AGUA_DISPARADA = (255, 255, 255)
COLOR_TOCADO = (255, 0, 0)
COLOR_TEXTO = (255, 255, 255)
COLOR_FONDO = (30, 30, 30)
COLOR_LINEA = (0, 0, 0)

FUENTE = pygame.font.SysFont("Arial", 20)
FUENTE_TITULO = pygame.font.SysFont("Arial", 24, bold=True)

class BatallaNaval:
    def __init__(self):
        self.tablero_j1 = [[0] * COLUMNAS for _ in range(FILAS)]
        self.tablero_j2 = [[0] * COLUMNAS for _ in range(FILAS)]
        
        self.barcos_totales = 5
        self.barcos_j1_restantes = self.barcos_totales
        self.barcos_j2_restantes = self.barcos_totales
        
        self.vidas_j1 = self.barcos_totales
        self.vidas_j2 = self.barcos_totales

        self.fase = 'COLOCACION_J1'

    def dibujar_tablero(self, x_offset, tablero, ocultar_barcos=False):
        for fila in range(FILAS):
            for col in range(COLUMNAS):
                x = x_offset + col * TAMANO_CASILLA
                y = MARGEN + fila * TAMANO_CASILLA
                rect = pygame.Rect(x, y, TAMANO_CASILLA, TAMANO_CASILLA)

                estado = tablero[fila][col]
                if estado == 0:
                    color = COLOR_AGUA
                elif estado == 1:
                    color = COLOR_AGUA if ocultar_barcos else COLOR_BARCO
                elif estado == 2:
                    color = COLOR_AGUA_DISPARADA
                elif estado == 3:
                    color = COLOR_TOCADO

                pygame.draw.rect(PANTALLA, color, rect)
                pygame.draw.rect(PANTALLA, COLOR_LINEA, rect, 1)

    def dibujar(self):
        PANTALLA.fill(COLOR_FONDO)

        if self.fase == 'COLOCACION_J1':
            self.dibujar_tablero(MARGEN, self.tablero_j1, ocultar_barcos=False)
            self.mostrar_texto(f"Jugador 1: Coloca {self.barcos_j1_restantes} barcos", MARGEN, ALTO_PANTALLA - 80)
            
        elif self.fase == 'CAMBIO_A_J2':
            self.mostrar_texto("¡Turno del Jugador 2!", MARGEN, ALTO_PANTALLA - 80)
            self.mostrar_texto("Presiona ESPACIO para continuar...", MARGEN, ALTO_PANTALLA - 50)
            
        elif self.fase == 'COLOCACION_J2':
            self.dibujar_tablero(MARGEN, self.tablero_j2, ocultar_barcos=False)
            self.mostrar_texto(f"Jugador 2: Coloca {self.barcos_j2_restantes} barcos", MARGEN, ALTO_PANTALLA - 80)
            
        elif self.fase == 'CAMBIO_A_COMBATE':
            self.mostrar_texto("¡Empieza el combate!", MARGEN, ALTO_PANTALLA - 80)
            self.mostrar_texto("Presiona ESPACIO para el turno del J1...", MARGEN, ALTO_PANTALLA - 50)

        elif self.fase == 'COMBATE_J1':
            self.dibujar_tablero(MARGEN, self.tablero_j2, ocultar_barcos=True)
            self.mostrar_texto("TURNO JUGADOR 1: ¡ATACA!", MARGEN, ALTO_PANTALLA - 80)
            self.mostrar_texto("Haz clic para disparar al enemigo.", MARGEN, ALTO_PANTALLA - 50)

        elif self.fase == 'COMBATE_J2':
            self.dibujar_tablero(MARGEN, self.tablero_j1, ocultar_barcos=True)
            self.mostrar_texto("TURNO JUGADOR 2: ¡ATACA!", MARGEN, ALTO_PANTALLA - 80)
            self.mostrar_texto("Haz clic para disparar al enemigo.", MARGEN, ALTO_PANTALLA - 50)

        elif self.fase == 'FIN':
            ganador = "Jugador 1" if self.vidas_j2 == 0 else "Jugador 2"
            texto = FUENTE_TITULO.render(f"GANO EL {ganador.upper()}", True, COLOR_TOCADO)
            PANTALLA.blit(texto, (MARGEN, ALTO_PANTALLA - 70))

        pygame.display.flip()

    def mostrar_texto(self, mensaje, x, y):
        texto = FUENTE.render(mensaje, True, COLOR_TEXTO)
        PANTALLA.blit(texto, (x, y))

    def obtener_casilla_clic(self, pos, offset_x=MARGEN):
        x, y = pos
        if offset_x <= x < offset_x + (COLUMNAS * TAMANO_CASILLA) and MARGEN <= y < MARGEN + (FILAS * TAMANO_CASILLA):
            col = (x - offset_x) // TAMANO_CASILLA
            fila = (y - MARGEN) // TAMANO_CASILLA
            return fila, col
        return None

    def manejar_clic(self, pos):
        if self.fase == 'COLOCACION_J1':
            casilla = self.obtener_casilla_clic(pos)
            if casilla:
                f, c = casilla
                if self.tablero_j1[f][c] == 0:
                    self.tablero_j1[f][c] = 1
                    self.barcos_j1_restantes -= 1
                    if self.barcos_j1_restantes == 0:
                        self.fase = 'CAMBIO_A_J2'

        elif self.fase == 'COLOCACION_J2':
            casilla = self.obtener_casilla_clic(pos)
            if casilla:
                f, c = casilla
                if self.tablero_j2[f][c] == 0:
                    self.tablero_j2[f][c] = 1
                    self.barcos_j2_restantes -= 1
                    if self.barcos_j2_restantes == 0:
                        self.fase = 'CAMBIO_A_COMBATE'

        elif self.fase == 'COMBATE_J1':
            casilla = self.obtener_casilla_clic(pos, MARGEN)
            if casilla:
                f, c = casilla
                if self.tablero_j2[f][c] == 0:
                    self.tablero_j2[f][c] = 2
                    self.fase = 'COMBATE_J2'
                elif self.tablero_j2[f][c] == 1:
                    self.tablero_j2[f][c] = 3
                    self.vidas_j2 -= 1
                    if self.vidas_j2 == 0: self.fase = 'FIN'
                    else: self.fase = 'COMBATE_J2'

        elif self.fase == 'COMBATE_J2':
            casilla = self.obtener_casilla_clic(pos, MARGEN)
            if casilla:
                f, c = casilla
                if self.tablero_j1[f][c] == 0:
                    self.tablero_j1[f][c] = 2
                    self.fase = 'COMBATE_J1'
                elif self.tablero_j1[f][c] == 1:
                    self.tablero_j1[f][c] = 3
                    self.vidas_j1 -= 1
                    if self.vidas_j1 == 0: self.fase = 'FIN'
                    else: self.fase = 'COMBATE_J1'

def main():
    juego = BatallaNaval()
    reloj = pygame.time.Clock()

    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                juego.manejar_clic(evento.pos)
                
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    if juego.fase == 'CAMBIO_A_J2':
                        juego.fase = 'COLOCACION_J2'
                    elif juego.fase == 'CAMBIO_A_COMBATE':
                        juego.fase = 'COMBATE_J1'

        juego.dibujar()
        reloj.tick(30)

if __name__ == "__main__":
    main()