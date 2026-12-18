"""Demarrage et arret automatiques du serveur WebTours.

Le serveur est lance seulement s'il ne repond pas deja. Il n'est arrete a la
fin des tests que si c'est ce module qui l'a lance.
"""
import os
import platform
import signal
import subprocess
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse

DEFAULT_HOME = r"D:\Web Tours 1.0\WebTours"
IS_WINDOWS = platform.system() == "Windows"


def is_up(url, timeout=2):
    """True si le serveur repond (meme avec une erreur 4xx)."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return resp.status < 500
    except urllib.error.HTTPError as err:
        return err.code < 500
    except Exception:
        return False


class WebToursServer:
    def __init__(self, base_url, home=None, start_cmd=None, wait=90, log_path=None):
        self.base_url = base_url.rstrip("/")
        self.probe_url = self.base_url + "/index.htm"
        self.port = urlparse(self.base_url).port or 80
        self.home = home or DEFAULT_HOME
        self.start_cmd = start_cmd
        self.wait = wait
        self.log_path = log_path
        self.proc = None
        self.started_by_us = False

    # ------------------------------------------------------------ demarrage
    def _command(self):
        if self.start_cmd:
            return self.start_cmd
        if IS_WINDOWS:
            return "startserver.bat"
        raise RuntimeError(
            "Demarrage automatique pris en charge sous Windows uniquement. "
            "Lancez WebTours a la main ou passez --wt-start-cmd.")

    def start(self):
        """Lance WebTours si besoin. Retourne True si on l'a lance."""
        if is_up(self.probe_url):
            print(f"[webtours] deja en ligne sur {self.probe_url}")
            return False
        if not os.path.isdir(self.home):
            raise RuntimeError(
                f"Dossier WebTours introuvable: {self.home}\n"
                "Indiquez le bon dossier avec --wt-home ou la variable WT_HOME "
                "(le dossier qui contient startserver.bat).")
        cmd = self._command()
        log = None
        if self.log_path:
            os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
            log = open(self.log_path, "w", encoding="utf-8", errors="replace")
        kwargs = {}
        if IS_WINDOWS:
            kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        print(f"[webtours] demarrage: {cmd} (dossier {self.home})")
        self.proc = subprocess.Popen(
            cmd, cwd=self.home, shell=True, stdin=subprocess.DEVNULL,
            stdout=log or subprocess.DEVNULL, stderr=subprocess.STDOUT, **kwargs)
        self.started_by_us = True

        # startserver.bat peut rendre la main tout de suite : on attend la reponse HTTP.
        end = time.time() + self.wait
        while time.time() < end:
            if is_up(self.probe_url):
                print("[webtours] serveur pret")
                return True
            time.sleep(1)
        self.stop()
        raise RuntimeError(
            f"WebTours ne repond pas apres {self.wait} s sur {self.probe_url}.\n"
            "Verifiez : Java 8 et Strawberry Perl installes, port libre, "
            "et le journal reports/webtours_server.log.")

    # ------------------------------------------------------------ arret
    def _kill_port_windows(self):
        out = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True,
                             text=True, errors="replace").stdout
        pids = set()
        for line in out.splitlines():
            parts = line.split()
            if len(parts) >= 5 and parts[1].endswith(f":{self.port}") and parts[3] == "LISTENING":
                pids.add(parts[4])
        for pid in pids:
            subprocess.run(["taskkill", "/PID", pid, "/T", "/F"], capture_output=True)

    def stop(self):
        if not self.started_by_us or self.proc is None:
            return
        print("[webtours] arret du serveur")
        try:
            if IS_WINDOWS:
                subprocess.run(["taskkill", "/PID", str(self.proc.pid), "/T", "/F"],
                               capture_output=True)
                self._kill_port_windows()  # serveur lance via `start`, hors de l'arbre
            else:
                os.killpg(os.getpgid(self.proc.pid), signal.SIGTERM)
        except Exception as err:  # arret au mieux
            print(f"[webtours] arret incomplet: {err}")
        self.started_by_us = False
