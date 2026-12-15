#ruff: noqa: I001, PLW1510, PLR1711

import os
import shutil
import pathlib
import subprocess
import tomllib as toml
from typing import Any

def main() -> None:
    os.chdir(f"{pathlib.Path(__file__).parent}")

    repoName: str = ""
    pkgs: list[str]

    with open("cfg.toml", "rb") as f:
        data: dict[str, Any] = toml.load(f)
        repoName = data["repo_name"]
        pkgs = data["pkgs"]

    os.chdir(f"{os.getcwd()}/x86_64")

    remove(f"{repoName}.db")
    remove(f"{repoName}.files")

    preArchived: list[str] = []
    for path in pathlib.Path(os.getcwd()).iterdir():
        if path.suffix != ".zst": continue
        preArchived.append(path.name)
        shutil.move(path, "archive")

    for pkg in pkgs:
        subprocess.run ([
            "wget",
            "-O",
            "PKGBUILD",
            pkg
        ])

        subprocess.run(["makepkg", "-f"])

        for path in pathlib.Path("./").iterdir():
            if (
                path.suffix == ".zst"
            or path.name == "archive"
            ): continue

            remove(str(path))

    for path in pathlib.Path(os.getcwd()).iterdir():
        if path.suffix != ".zst": continue

        subprocess.run ([
            "repo-add",
            f"{repoName}.db.tar.gz",
            path
        ])

        if path.name not in preArchived: continue
        preArchived.remove(path.name)
        remove(f"archive/{path.name}")

    for ext in [
        ".db",
        ".files",
        ".db.tar.gz.old",
        ".files.tar.gz.old"
    ]: remove(f"{repoName}{ext}")

    renameDB = lambda x : os.rename (
        f"{repoName}.{x}.tar.gz",
        f"{repoName}.{x}"
    )
    renameDB("db")
    renameDB("files")

    return#main

def remove(path: str) -> None:
    if not os.path.exists(path): return

    if os.path.isdir(path):
        shutil.rmtree(path)
    else:
        os.remove(path)

    return#remove

if __name__ == "__main__": main()