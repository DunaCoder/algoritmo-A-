import pygame
import sys
import heapq 

# Inicializar Pygame
pygame.init()

# --- Definir colores ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
ORANGE = (255, 165, 0) # Nuevo color para el nodo de inicio
TURQUOISE = (64, 224, 208) # Nuevo color para el nodo de destino
PURPLE = (128, 0, 128) # Color para el nodo del camino
GREEN = (0, 255, 0)   # Color para nodos cerrados
RED = (255, 0, 0)     # Color para nodos abiertos

# --- Configuración de la cuadrícula ---
rows = 50
cols = 50
cell_size = 20

# --- Clase Node (no la corregí, solo añadí el método draw) ---
class Node:
    def __init__(self, row, col, cell_size):
        self.row = row
        self.col = col
        self.x = col * cell_size
        self.y = row * cell_size
        
        # Atributos de estado
        self.is_start = False
        self.is_end = False
        self.is_wall = False
        self.is_path = False
        self.is_open = False
        self.is_closed = False
       

        self.g_score = float('inf')  # Costo desde el nodo inicial
        self.h_score = 0  
        self.f_score = float('inf')  # Costo total
        self.came_from = None  # Nodo padre para reconstruir el camino
        self.neighbors = []  # Vecinos del nodo
     
        self.cell_size = cell_size

    def draw(self, screen):
            """
            Dibuja el nodo en la pantalla con el color correspondiente según su estado.
            """
            # Determina el color del nodo
            if self.is_start:
                color = ORANGE
            elif self.is_end:
                color = TURQUOISE
            elif self.is_wall:
                color = BLACK
            elif self.is_path:
                color = PURPLE
            elif self.is_closed:
                color = GREEN
            elif self.is_open:
                color = RED
            else:
                color = WHITE
            # Dibuja el rectángulo sólido
            pygame.draw.rect(screen, color, (self.x, self.y, self.cell_size, self.cell_size))
            pygame.draw.rect(screen, BLACK, (self.x, self.y, self.cell_size, self.cell_size), 1)

      #Este método es necesario para que heapq (cola de prioridad) compare nodos
    def __lt__(self, other):
                return self.f_score < other.f_score


def heuristic(node1, node2):
    # Usar la distancia de Manhattan como heurística
    return abs(node1.row - node2.row) + abs(node1.col - node2.col)

def update_neighbors(grid, rows, cols):
   for row in range(rows):
        for col in range(cols):
            node = grid[row][col]
            # Vecino de arriba
            if node.row > 0:
                node.neighbors.append(grid[node.row - 1][node.col])
            # Vecino de abajo
            if node.row < rows - 1:
                node.neighbors.append(grid[node.row + 1][node.col])
            # Vecino de la izquierda
            if node.col > 0:
                node.neighbors.append(grid[node.row][node.col - 1])
            # Vecino de la derecha
            if node.col < cols - 1:
                node.neighbors.append(grid[node.row][node.col + 1])

def reconstruct_path(current_node):
    while current_node.came_from:
            current_node = current_node.came_from
            current_node.is_path = True
        

# --- Función para crear la cuadrícula de nodos ---
def created_grid(rows, cols, cell_size):
    grid = []
    for row in range(rows):
        grid.append([])
        for col in range(cols):
            node = Node(row, col, cell_size)
            grid[row].append(node)
    return grid

def draw_all(grid, screen):
    for row in grid:
        for node in row:
            node.draw(screen)

# --- aqui se aplica el algoritmo ---

def algorithm(grid, start_node, end_node, screen, rows, cols, clock):
    count = 0
    open_set = [(start_node.f_score, count, start_node)]
    open_set_hash = {start_node}
    start_node.g_score = 0
    start_node.h_score = heuristic(start_node, end_node)
    start_node.f_score = start_node.h_score

    while open_set:
        # Permite al usuario cerrar la ventana durante la visualización
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        
        # Obtiene el nodo con el f_score más bajo de la cola de prioridad
        current_node = heapq.heappop(open_set)[2]
        open_set_hash.remove(current_node)

        if current_node == end_node:
            reconstruct_path(end_node)
            end_node.is_end = True
            start_node.is_start = True
            return True  # Se encontró el camino

        current_node.is_closed = True # Marca el nodo como visitado

        # Revisa a los vecinos
        for neighbor in current_node.neighbors:
            if neighbor.is_wall or neighbor.is_closed:
                continue
            
            # Calcula el g_score temporal
            temp_g_score = current_node.g_score + 1

            if temp_g_score < neighbor.g_score:
                neighbor.came_from = current_node
                neighbor.g_score = temp_g_score
                neighbor.h_score = heuristic(neighbor, end_node)
                neighbor.f_score = neighbor.g_score + neighbor.h_score
                
                if not neighbor.is_open:
                    count += 1
                    heapq.heappush(open_set, (neighbor.f_score, count, neighbor))
                    neighbor.is_open = True
                    open_set_hash.add(neighbor)
        
        # Dibuja la cuadrícula para mostrar la visualización en cada paso
        draw_all(grid,screen)
        pygame.display.flip()
        clock.tick(120) 
        
    return False # No se encontró el camino

# --- Crear la ventana ---
screen_width = cols * cell_size
screen_height = rows * cell_size
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Visualizador de Pathfinding")

# Configurar el reloj del juego
clock = pygame.time.Clock()

# --- Variables del juego ---
grid = created_grid(rows, cols, cell_size)
update_neighbors(grid, rows, cols)
start_node = None
end_node = None

# --- Bucle principal del juego (Corregido) ---
screen_width = cols * cell_size
screen_height = rows * cell_size
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Visualizador de Pathfinding A*")

clock = pygame.time.Clock()

grid = created_grid(rows, cols, cell_size)
update_neighbors(grid, rows, cols) # Se llama aquí, una sola vez

start_node = None
end_node = None
running = True

while running:
    # --- PROCESO DE EVENTOS ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if pygame.mouse.get_pressed()[0]:
            mouse_pos = pygame.mouse.get_pos()
            row = mouse_pos[1] // cell_size
            col = mouse_pos[0] // cell_size
            
            if 0 <= row < rows and 0 <= col < cols:
                node = grid[row][col]
                
                if not start_node and node != end_node:
                    start_node = node
                    start_node.is_start = True
                elif not end_node and node != start_node:
                    end_node = node
                    end_node.is_end = True
                    # Ejecuta el algoritmo si ya está el nodo de inicio
                    if start_node:
                        # Limpia los estados previos antes de ejecutar el algoritmo
                        for row_nodes in grid:
                            for n in row_nodes:
                                n.is_open = False
                                n.is_closed = False
                                n.is_path = False
                                n.came_from = None
                                n.g_score = float('inf')
                                n.f_score = float('inf')
                        algorithm(grid, start_node, end_node, screen, rows, cols, clock)
                elif node != start_node and node != end_node:
                    node.is_wall = True

        elif pygame.mouse.get_pressed()[2]:
            mouse_pos = pygame.mouse.get_pos()
            row = mouse_pos[1] // cell_size
            col = mouse_pos[0] // cell_size
            
            if 0 <= row < rows and 0 <= col < cols:
                node = grid[row][col]
                node.is_wall = False
                if node == start_node:
                    start_node.is_start = False
                    start_node = None
                elif node == end_node:
                    end_node.is_end = False
                    end_node = None
                
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and start_node and end_node:
                # Limpia los estados previos antes de ejecutar el algoritmo
                for row in grid:
                    for node in row:
                        node.is_open = False
                        node.is_closed = False
                        node.is_path = False
                        node.came_from = None
                        node.g_score = float('inf')
                        node.f_score = float('inf')
                algorithm(grid, start_node, end_node, screen, rows, cols, clock)
            
            if event.key == pygame.K_c:
                start_node = None
                end_node = None
                grid = created_grid(rows, cols, cell_size)
                update_neighbors(grid, rows, cols)

    # --- DIBUJAR EN PANTALLA ---
    draw_all(grid, screen) # Llama a la función draw_all

    # Mostrar mensaje de ayuda
    font = pygame.font.SysFont(None, 28)
    text = font.render('Presiona "C" para limpiar la pantalla', True, RED)
    screen.blit(text, (10, 10))

    # --- ACTUALIZAR PANTALLA ---
    pygame.display.flip()
    
    clock.tick(60)

pygame.quit()
sys.exit()