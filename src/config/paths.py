from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen= True, kw_only= True)
class ApplicationPaths:
    """
    Dataclass of resolved paths to be used by the application.
    """
    config: Path
    user_config_file: Path
    HSDIR: Path
    hostname_path: Path
    tor_data: Path
    tor_binary: Path
    app_binary: Path
    database_file: Path
    torrc: Path
    libraries: Path 

paths: ApplicationPaths | None = None

def initialize_paths(paths_object: object)-> None:
    """
    Initialize all the paths globally.

    Note:
    -----
    Paths object should be an object with params similar to either:
        - ApplicationPaths (src/config/paths)
        - ResolvedPaths (platforms/paths/load_paths)
    """
    global paths

    paths = ApplicationPaths(**paths_object.__dict__) # pyright: ignore[reportAny]
    