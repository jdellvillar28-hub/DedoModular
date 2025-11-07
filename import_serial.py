import serial
import time
import csv
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# ===================== CONFIGURACIÓN ===================== #
PORT = 'COM5'        # <-- CAMBIA ESTO por tu puerto (COM4, COM5, etc.)
BAUDRATE = 115200    # <-- CAMBIA SI TU MCU USA OTRO BAUD

WINDOW_SEC = 10.0    # Duración de la ventana visible en la gráfica (segundos)

YMIN = -20           # Límite inferior eje Y (ajusta a tus valores)
YMAX = 90            # Límite superior eje Y

OUTPUT_FILE = "datos_serial.csv"   # Nombre del archivo de salida
# ========================================================= #

# Abrir el puerto serial
ser = serial.Serial(PORT, BAUDRATE, timeout=0.1)

# Listas para registro completo (log)
t_log = []
x_log = []
y_log = []
z_log = []

# Listas para la ventana que se grafica (últimos WINDOW_SEC s)
t_vals = []
x_vals = []
y_vals = []
z_vals = []

start_time = time.time()

# ===================== CONFIGURAR FIGURA ===================== #
fig, ax = plt.subplots()

# Líneas de P1, P2, P3
line_x, = ax.plot([], [], label='P1')
line_y, = ax.plot([], [], label='P2')
line_z, = ax.plot([], [], label='P3')

ax.set_xlabel('Tiempo [s]')
ax.set_ylabel('Valor')
ax.set_ylim(YMIN, YMAX)
ax.set_xlim(0, WINDOW_SEC)
ax.grid(True)
ax.legend()

# Textos para mostrar el valor actual de cada variable
text_p1 = ax.text(0.02, 0.95, "P1 = ---", transform=ax.transAxes, va='top')
text_p2 = ax.text(0.02, 0.90, "P2 = ---", transform=ax.transAxes, va='top')
text_p3 = ax.text(0.02, 0.85, "P3 = ---", transform=ax.transAxes, va='top')


def update(frame):
    global t_vals, x_vals, y_vals, z_vals

    current_time = time.time()
    elapsed = current_time - start_time

    # Leer todo lo que haya en el buffer serial
    while ser.in_waiting:
        raw = ser.readline().decode('ascii', errors='ignore').strip()
        if not raw:
            continue

        # Esperamos líneas del tipo:  -0.4,5.7,-0.6
        try:
            sx, sy, sz = raw.split(',')
            x = float(sx)
            y = float(sy)
            z = float(sz)
        except ValueError:
            print("Línea inválida:", raw)
            continue

        t = time.time() - start_time

        # Guardar en listas de log (todo el registro)
        t_log.append(t)
        x_log.append(x)
        y_log.append(y)
        z_log.append(z)

        # Guardar también en listas de la ventana visible
        t_vals.append(t)
        x_vals.append(x)
        y_vals.append(y)
        z_vals.append(z)

    # Actualizar la gráfica si tenemos datos
    if t_vals:
        # Ventana visible: últimos WINDOW_SEC segundos
        t_max = t_vals[-1]
        t_min = max(0, t_max - WINDOW_SEC)

        # Recortar listas para la ventana visible
        while t_vals and t_vals[0] < t_min:
            t_vals.pop(0)
            x_vals.pop(0)
            y_vals.pop(0)
            z_vals.pop(0)

        # Actualizar curvas
        line_x.set_data(t_vals, x_vals)
        line_y.set_data(t_vals, y_vals)
        line_z.set_data(t_vals, z_vals)

        ax.set_xlim(t_min, t_max)

        # Actualizar textos con los últimos valores
        text_p1.set_text(f"P1 = {x_vals[-1]:.3f}")
        text_p2.set_text(f"P2 = {y_vals[-1]:.3f}")
        text_p3.set_text(f"P3 = {z_vals[-1]:.3f}")

        # Si también los quieres en consola, descomenta:
        # print(f"P1={x_vals[-1]:.3f}, P2={y_vals[-1]:.3f}, P3={z_vals[-1]:.3f}")

    return line_x, line_y, line_z, text_p1, text_p2, text_p3


ani = FuncAnimation(fig, update, interval=50, blit=True)

print(f"Leyendo del puerto {PORT} a {BAUDRATE} baud...")
print(f"Ventana visible de {WINDOW_SEC} segundos.")
print("Cierra la ventana de la gráfica para terminar y guardar el CSV.")

try:
    plt.show()
finally:
    # Cerramos el puerto primero
    ser.close()
    print("Puerto serial cerrado.")

    # Guardar los datos en CSV
    if t_log:
        print(f"Guardando datos en '{OUTPUT_FILE}'...")
        with open(OUTPUT_FILE, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["tiempo_s", "P1", "P2", "P3"])
            for t, x, y, z in zip(t_log, x_log, y_log, z_log):
                writer.writerow([f"{t:.3f}", x, y, z])

        print("Datos guardados correctamente.")
    else:
        print("No se registraron datos, no se creó archivo CSV.")
