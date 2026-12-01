from os import makedirs
from zipfile import ZipFile, BadZipFile
from tqdm import tqdm
from pathlib import Path, PurePosixPath

from src.utils.write_logs import log_info, log_error, log_warning


def extract_zip(file_to_extract, path_to_extract):
    makedirs(path_to_extract, exist_ok=True)

    log_info(f"File to extract: {file_to_extract}; " f"Path to extract: {path_to_extract}")

    try:
        with ZipFile(file_to_extract, "r") as zip_ref:
            files = zip_ref.infolist()

            destination = Path(path_to_extract).resolve()

            for file_to_extract in files:
                file_relative_path = Path(file_to_extract.filename)
                path_parts = PurePosixPath(file_relative_path).parts

                for part in path_parts:
                    if part == "..":
                        log_error(f"Invalid file path in ZIP: {file_to_extract.filename}")
                        log_warning(f"Skipping extraction of {file_to_extract.filename} due to security concerns.")

                        return False

                target = (destination / file_to_extract.filename).resolve()

                try:
                    target.relative_to(destination)
                except ValueError:
                    log_error(f"Invalid file path in ZIP: {file_to_extract.filename}")
                    log_warning(f"Skipping extraction of {file_to_extract.filename} due to security concerns.")

                    return False

            with tqdm(total=len(files), desc="Extracting", ascii=" ━", unit="B", unit_scale=True, ncols=100, colour="white", bar_format="{desc} {percentage:3.0f}% |{bar}| ""{n_fmt}/{total_fmt} @ {rate_fmt}",) as pbar:

                for file in files:
                    zip_ref.extract(file, path_to_extract)
                    pbar.update(1)

        log_info(f"Successfully extracted {file_to_extract}")
        return True

    except FileNotFoundError:
        log_error(f"ZIP file not found: {file_to_extract}")
        return False

    except BadZipFile:
        log_error(f"Invalid or corrupted ZIP file: {file_to_extract}")
        return False

    except Exception as error:
        log_error(f"Error extracting {file_to_extract}: {error}")
        return False