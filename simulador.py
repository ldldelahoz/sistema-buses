# simulador.py - USA RUTAS REALES DE LA BD VÍA API
import requests
import time
import random

BASE = 'http://localhost:5000'
API_BUSES = f'{BASE}/api/buses'
API_RUTAS = f'{BASE}/api/rutas'
API_UPDATE = f'{BASE}/api/actualizar-ubicacion'

class BusSim:
    def __init__(self, bus_id, empresa, ruta_id, puntos, direccion=0):
        self.bus_id = bus_id
        self.empresa = empresa
        self.ruta_id = ruta_id
        self.puntos = puntos          # lista ordenada de {lat,lng}
        self.idx = random.uniform(0, max(len(puntos)-1, 0))
        self.step_dir = 1 if direccion == 0 else -1
        self.velocidad = random.uniform(25, 45)
        self.last_direccion = direccion

    def actualizar_ruta(self, puntos, direccion):
        if puntos:
            self.puntos = puntos
        # si el conductor invirtió la ruta, cambiamos el sentido
        if direccion != self.last_direccion:
            self.step_dir *= -1
            self.last_direccion = direccion

    def mover(self):
        if len(self.puntos) < 2:
            return None
        self.idx += self.step_dir * 0.15
        if self.idx >= len(self.puntos) - 1:
            self.idx = len(self.puntos) - 1.05
            self.step_dir = -1
        elif self.idx <= 0:
            self.idx = 0.05
            self.step_dir = 1

        i1 = int(self.idx)
        i2 = min(i1 + 1, len(self.puntos) - 1)
        frac = self.idx - i1
        p1, p2 = self.puntos[i1], self.puntos[i2]

        lat = p1['lat'] + (p2['lat'] - p1['lat']) * frac
        lng = p1['lng'] + (p2['lng'] - p1['lng']) * frac
        lat += random.uniform(-0.0002, 0.0002)
        lng += random.uniform(-0.0002, 0.0002)
        return lat, lng

def cargar_rutas():
    try:
        data = requests.get(API_RUTAS, timeout=3).json()
        rutas = {}
        for r in data.get('rutas', []):
            pts = sorted(r.get('puntos', []), key=lambda p: p.get('orden', 0))
            rutas[r['id']] = [{'lat': p['lat'], 'lng': p['lng']} for p in pts]
        return rutas
    except Exception as e:
        print("Error cargando rutas:", e)
        return {}

def main():
    print("🚀 Simulador con RUTAS REALES iniciado")
    simuladores = {}
    rutas_cache = cargar_rutas()

    while True:
        try:
            # recargar rutas cada tanto (por si el admin edita)
            if not rutas_cache:
                rutas_cache = cargar_rutas()

            buses_data = requests.get(API_BUSES, timeout=3).json().get('buses', [])
            for b in buses_data:
                bid = b['bus_id']
                rid = b.get('ruta_id')
                direccion = b.get('direccion', 0)
                puntos = rutas_cache.get(rid)

                if not puntos:
                    continue

                if bid not in simuladores:
                    simuladores[bid] = BusSim(bid, b['empresa'], rid, puntos, direccion)
                else:
                    simuladores[bid].actualizar_ruta(puntos, direccion)

            # mover todos
            for bid, sim in simuladores.items():
                pos = sim.mover()
                if pos:
                    lat, lng = pos
                    requests.post(API_UPDATE, json={
                        'bus_id': bid,
                        'lat': lat,
                        'lng': lng,
                        'velocidad': round(sim.velocidad + random.uniform(-5, 5), 1)
                    }, timeout=1)

            time.sleep(1)

        except KeyboardInterrupt:
            print("\n👋 Simulador detenido")
            break
        except Exception as e:
            print("⚠️ Error ciclo:", e)
            time.sleep(2)

if __name__ == '__main__':
    main()