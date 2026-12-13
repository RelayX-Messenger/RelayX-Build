from dataclasses import dataclass
from pathlib import Path
import tomllib
from typing import Any


@dataclass(frozen= True, kw_only= True)
class ResolvedPaths:
    """
    Dataclass of resolved paths to be used by the application.
    """
    config: Path
    user_config_file: Path

    HSDIR: Path # Everything below, unless separated by a newline is under HSDIR
    hostname_path: Path
    tor_data: Path

    tor_binary: Path
    app_binary: Path

    database_file: Path
    torrc: Path
    libraries: Path 


def load_paths(config_path: Path)-> ResolvedPaths:
    """
    Resolve paths required for the application to function.
    """

    with config_path.open("rb") as f:
        config_file: dict[str, Any] = tomllib.load(f)

    cf_paths = config_file["paths"] # The 'paths' table in application.toml

    data_directory = Path(cf_paths["data_directory"]) #pyright: ignore[reportAny]
    installation_directory = Path(cf_paths["installation_directory"]) #pyright: ignore[reportAny]
    user_config_file = Path(cf_paths["user_config_file"]) #pyright: ignore[reportAny]

    HSDIR = data_directory / "tor" / "HiddenService"

    return ResolvedPaths(
        config = config_path,
        user_config_file = user_config_file,
        
        HSDIR = HSDIR,
        hostname_path = HSDIR / "hostname",
        tor_data = data_directory / "tor" / "data",
        torrc = data_directory / "tor" / "torrc",
        database_file = data_directory / "database" / "relayx.db",

        tor_binary = installation_directory / "bin" / "tor" / "tor",
        libraries = installation_directory / "bin" / "libraries",
        app_binary = installation_directory / "app" / "relayx",
    )