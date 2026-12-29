"""Lance une ou plusieurs demandes de doublage (workflow doublage.yml) : fichiers pris et rangés dans la release rendus-3d.

.github/doublage.json = une demande (voir etsi/doublage.py) ou {"demandes": [chemins]}. Une demande qui échoue n'arrête pas les autres,
et les voix déjà payées sont rangées après chaque demande, même en cas d'échec."""

import json
import re
import subprocess
import sys
import tarfile
from pathlib import Path

R = "rendus-3d"


def gh(*a: str, **k):
    return subprocess.run(["gh", "release", *a], check=k.pop("check", True), text=True, **k)


def une(d: dict, dossier: Path) -> bool:
    nom, lang = d["nom"], d.get("lang", "es")
    assert re.fullmatch(r"[\w-]+", nom) and re.fullmatch(r"[a-z]{2,3}", lang), "nom ou langue invalide"
    nom = f"{nom}_{lang}"
    entree, sortie = dossier / "entree", dossier / "sortie"
    (sortie / "voix").mkdir(parents=True)
    entree.mkdir()
    for k in ("minutage", "fond"):
        a = d.get(k + "_asset", "")
        assert re.fullmatch(r"[\w.-]*", a), a
        if a:
            gh("download", R, "-p", a, "-D", str(entree), "--clobber")
            d[k] = str(entree / a)
    presents = gh("view", R, "--json", "assets", "--jq", ".assets[].name", capture_output=True).stdout.split()
    if f"{nom}.voix.tar" in presents:
        gh("download", R, "-p", f"{nom}.voix.tar", "-D", str(entree), "--clobber")
        with tarfile.open(entree / f"{nom}.voix.tar") as t:
            t.extractall(sortie / "voix", filter="data")
    (entree / "demande.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    code = subprocess.run([sys.executable, "-m", "etsi.doublage", str(entree / "demande.json"), str(sortie),
                           *(["--voix"] if d.get("voix_go") is True else [])]).returncode
    if any((sortie / "voix").glob("*.mp3")):
        with tarfile.open(sortie / f"{nom}.voix.tar", "w") as t:
            t.add(sortie / "voix", arcname=".")
    faits = [str(f) for f in sorted(sortie.glob(f"{nom}[._]*")) if f.is_file()]
    if faits:
        gh("upload", R, *faits, "--clobber")
    return code == 0


def main(chemin: str) -> int:
    d = json.loads(Path(chemin).read_text(encoding="utf-8"))
    demandes = [json.loads(Path(p).read_text(encoding="utf-8")) for p in d["demandes"]] if "demandes" in d else [d]
    rates = 0
    for i, x in enumerate(demandes):
        try:
            ok = une(x, Path("lot") / str(i))
        except Exception as e:  # noqa: BLE001 : les autres pistes doivent sortir quand même
            print(f"::error::{x.get('nom')} {x.get('lang')} : {e}")
            ok = False
        rates += not ok
    return int(rates > 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
