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

    rmDB = lambda x : os.remove(f"{repoName}.{x}")
    rmDB("db")
    rmDB("files")

    shutil.rmtree("pkgs")

    os.mkdir("pkgs")
    os.chdir(f"{os.getcwd()}/pkgs")

    for pkg in pkgs:
        subprocess.run ([
            "wget",
            "-O",
            "PKGBUILD",
            pkg
        ])

        subprocess.run(["makepkg"])

        for path in pathlib.Path("./").iterdir():
            if path.suffix == ".zst": continue

            if path.is_file():
                os.remove(path)
            else:
                shutil.rmtree(path)

    os.chdir(f"{pathlib.Path(__file__).parent}")
    print(os.getcwd())
    for path in pathlib.Path("pkgs").iterdir():
        print(path)
        subprocess.run ([
            "repo-add",
            f"{repoName}.db.tar.gz",
            path
        ])

    rmDB("db")
    rmDB("files")

    renameDB = lambda x : os.rename (
        f"{repoName}.{x}.tar.gz",
        f"{repoName}.{x}"
    )
    renameDB("db")
    renameDB("files")

    return#main

if __name__ == "__main__": main()