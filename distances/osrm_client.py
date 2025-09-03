# distances/osrm_client.py
import os
import time
import requests
from typing import List, Tuple, Optional, Dict, Any

class OSRMError(RuntimeError):
    """Raised when OSRM returns an error or an unexpected payload."""

class OSRM:
    """
    Tiny OSRM HTTP client.
    - Default base URL comes from env var OSRM_BASE_URL (fallback: http://localhost:5000)
    - You can override per instance: OSRM(base_url="http://localhost:5001") for France.
    - Key methods:
        * route_geojson(a, b): detailed road geometry for a->b (for pretty maps)
        * table(coords, ...): many-to-many distance/time matrices (fast for big batches)
    """

    def __init__(self, base_url: Optional[str] = None, timeout: int = 120, retries: int = 2, backoff: float = 0.5):
        """
        :param base_url: OSRM server root (e.g., http://localhost:5000). If None, read OSRM_BASE_URL env.
        :param timeout: seconds before giving up a single HTTP request.
        :param retries: how many times to retry on transient network errors.
        :param backoff: seconds to sleep between retries, multiplied each attempt.
        """
        base = base_url or os.getenv("OSRM_BASE_URL", "http://localhost:5000")
        self.base = base.rstrip("/")
        self.timeout = timeout
        self.retries = retries
        self.backoff = backoff

    # ---------------------------
    # Internal helper for GET with retry
    # ---------------------------
    def _get(self, path: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base}{path}"
        last_err = None
        for attempt in range(self.retries + 1):
            try:
                r = requests.get(url, params=params, timeout=self.timeout)
                r.raise_for_status()
                data = r.json()
                # OSRM typically includes 'code': 'Ok' on success
                if isinstance(data, dict) and data.get("code") in (None, "Ok"):
                    return data
                raise OSRMError(f"Unexpected OSRM payload: {data}")
            except (requests.RequestException, ValueError) as e:
                last_err = e
                if attempt < self.retries:
                    time.sleep(self.backoff * (2 ** attempt))
                else:
                    break
        raise OSRMError(f"OSRM GET failed after retries: {url} :: {last_err}")

    # ---------------------------
    # Public API
    # ---------------------------
    def route_geojson(self, a: Tuple[float, float], b: Tuple[float, float]) -> List[List[float]]:
        """
        Get full road geometry between two points.
        :param a: (lon, lat)
        :param b: (lon, lat)
        :return: list of [lon, lat] coordinates along the road path
        """
        path = f"/route/v1/driving/{a[0]},{a[1]};{b[0]},{b[1]}"
        params = {"overview": "full", "geometries": "geojson"}
        data = self._get(path, params)
        try:
            return data["routes"][0]["geometry"]["coordinates"]
        except (KeyError, IndexError) as e:
            raise OSRMError(f"Malformed route response: {data}") from e

    def table(
        self,
        coords: List[Tuple[float, float]],
        sources: Optional[List[int]] = None,
        destinations: Optional[List[int]] = None,
        annotations: Tuple[str, ...] = ("distance", "duration"),
    ) -> Dict[str, Any]:
        """
        Get many-to-many matrix for distances/durations.
        :param coords: list of (lon, lat). Indices are used by 'sources'/'destinations'
        :param sources: subset indices to act as sources (default: all)
        :param destinations: subset indices to act as destinations (default: all)
        :param annotations: any of ("distance","duration")
        :return: OSRM /table response dict with 'distances' and/or 'durations'
        """
        coords_str = ";".join([f"{lon},{lat}" for lon, lat in coords])
        params = {"annotations": ",".join(annotations)}
        if sources is not None:
            params["sources"] = ";".join(map(str, sources))
        if destinations is not None:
            params["destinations"] = ";".join(map(str, destinations))
        path = f"/table/v1/driving/{coords_str}"
        return self._get(path, params)

    # (Optional) quick health ping (not an official OSRM endpoint—just test a tiny table)
    def health(self) -> bool:
        try:
            _ = self.table([(0.0, 0.0)], [0], [0], annotations=("distance",))
            return True
        except OSRMError:
            return False