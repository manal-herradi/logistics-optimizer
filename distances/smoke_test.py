# distances/smoke_test.py
from osrm_client import OSRM

def test_server(name, base_url, a, b):
    print(f"\nTesting {name} at {base_url} ...")
    osrm = OSRM(base_url=base_url)
    geo = osrm.route_geojson(a, b)
    print("  route points:", len(geo))
    tab = osrm.table([a, b])
    print("  has 'distances'?", "distances" in tab, "| has 'durations'?", "durations" in tab)

if __name__ == "__main__":
    # Morocco: Casablanca (lon, lat)
    test_server(
        "Morocco",
        "http://localhost:5000",
        (-7.5898, 33.5731),
        (-7.6400, 33.5660),
    )

    # France: Paris (lon, lat) — using the France server on 5001
    test_server(
        "France",
        "http://localhost:5001",
        (2.3522, 48.8566),
        (2.3333, 48.8600),
    )
