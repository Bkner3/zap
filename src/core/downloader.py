from threading import Thread
from shutil import move
from pathlib import Path

import os
lazy  from sys import exit as sys_exit
import requests

from tqdm import tqdm
from colorama import Fore, Style

lazy from src.zap_path import PathManager
lazy from src.utils.json_utils import read_json
lazy from src.utils.zip_utils import extract_zip
lazy from src.core.search import search_repo_packages
lazy from src.utils.write_logs import log_info, log_debug, log_error, log_warning
lazy from src.utils.hash import calculate_hash

CHUNK_SIZE = 4096


def get_context():
    log_info("Setting and returning the download context.")
    return {
        "repos": read_json(PathManager.get("repos_file")).get("repos", []),
        "ext": PathManager.get("ext"),
        "download": PathManager.get("download"),
        "tmp": PathManager.get("tmp"),
        "tmp_packages": PathManager.get("tmp_packages"),
    }


def download(url, output_name, file_type, cfg, position=0):
    base_dir = cfg["download"] if file_type == "Index" else cfg["ext"]
    output_path = os.path.join(base_dir, output_name)
    headers = {"User-Agent": "ZAP-PackageManager"}
    
    try:
        with requests.get(url, stream=True, headers=headers) as response:
            if response.status_code != 200:
                if file_type != "Index":
                    log_error(f"Failed to download: {url}")
                    print(Fore.RED + f"Failed to download: {url}")
                return None

            log_info(f"Output Directory: {output_path}")
            total = int(response.headers.get("content-length", 0))
            
            with open(output_path, "wb") as file, tqdm(
                total=total if total > 0 else None,
                unit="B",
                unit_scale=True,
                desc=output_name,
                ncols=100,
                ascii=" ━",
                colour="white",
                position=position,
                leave=True,
                bar_format="{desc} {percentage:3.0f}% |{bar}| {n_fmt}/{total_fmt} @ {rate_fmt}",
            ) as progress:

                for chunk in response.iter_content(CHUNK_SIZE):
                    if not chunk:
                        continue
                    file.write(chunk)
                    progress.update(len(chunk))

            content_type = response.headers.get("Content-Type", "")
            if "application/json" in content_type:
                log_info(f"Processing downloaded file as API/JSON: {output_path}")
                return read_json(output_path)
                    
        log_info(f"This url ({url}) was downloaded")
        return output_path

    except requests.RequestException:
        print(Fore.RED + f"Error downloading: {url}")
        return None


def download_index(cfg):
    log_info("Starting repository index update")
    print(Style.BRIGHT + Fore.BLUE + "Starting repository index update")

    repos = cfg["repos"]
    tmp_path = cfg["tmp"]

    if not repos:
        log_warning("No repositories configured.")
        print(Fore.YELLOW + "No repositories configured.")
        print(Fore.YELLOW + "Please add a repository using the 'zap repo-add <repo_url>' command.")
        sys_exit(0)

    for repo_url in repos:
        repo_filename = (
            repo_url.replace("http://", "")
            .replace("https://", "")
            .replace(":", "_")
            .rstrip("/")
            .replace("/", "_")
        )

        index_url = f"{repo_url.rstrip('/')}/index.zip"
        log_info(f"Updating: {index_url}")
        print(f"\nUpdating: {index_url}")

        zip_path = download(
            index_url,
            f"{repo_filename}.zip",
            "Index",
            cfg
        )

        if not zip_path:
            log_warning(f"Skipping repository: {repo_url}")
            print(Fore.YELLOW + f"Skipping repository: {repo_url}")
            continue

        extract_zip(zip_path, tmp_path)
        os.remove(zip_path)

        index_file = os.path.join(tmp_path, "index.json")
        
        if not os.path.exists(index_file):
            continue

        final_path = os.path.join(tmp_path, f"{repo_filename}.json")

        if os.path.exists(final_path):
            os.remove(final_path)

        os.rename(index_file, final_path)
        log_info(f"Renamed {index_file} to {final_path}")


def only_download(packages, process="package", download_dependencies=True):
    cfg = get_context()
    if process == "update":
        pass
    else:
        download_index(cfg)

    data = search_repo_packages(packages, search_dependencies=download_dependencies)
    packages_to_download = data.get("packages", [])
    missing = data.get("missing", [])
    notsupported = data.get("os_notsupported", [])

    if not packages_to_download:
 
        print(Fore.YELLOW + "No packages found.")
        log_warning("No packages found.")
        return {"downloaded": [], "failed": packages, "missing": missing}

    threads = []
    downloaded = []
    failed = []
    print(Style.BRIGHT + Fore.BLUE + "\nStarting package download\n")
    log_info("Starting package download.")

    for position, package in enumerate(packages_to_download):
        url = package["url"]
        version = package["version"]
        name = package["name"]
        expected_hash = package["hash"]
        
        log_info(f"Name: {name}, URL: {url}")

        extension = Path(url).suffix
        output_name = f"{name}-{package['version']}{extension}"

        thread = Thread(
            target=download_worker, 
            args=(url,output_name,cfg,downloaded,failed,name,version, expected_hash, position)
        )   

        thread.start()
        threads.append(thread)

    for thread in threads:
        thread.join()
    
    log_info(f"Downloaded:{downloaded}, Failed: {failed}, Missing: {missing}")
    return {
        "downloaded": downloaded,
        "failed": failed,
        "missing": missing,
        "os_notsupported": notsupported 
    }


def download_to(packages, destination):

    cfg = get_context()

    ext_path = cfg["ext"]

    before = set(os.listdir(ext_path))

    only_download(packages, "package", download_dependencies=False)

    after = set(os.listdir(ext_path))

    new_files = after - before

    for file_name in new_files:
        source = os.path.join(ext_path, file_name)
        target = os.path.join(destination, file_name)
        log_info(f"Moving: {source} to {target}")        
        move(source, target)


def download_worker(
    url,
    output_name,
    cfg,
    downloaded,
    failed,
    name,
    version,
    expected_hash,
    position
):
    result = download(url, output_name, "package", cfg, position=position )
    log_info(f"Checking the integrity of {result}")
    if result and os.path.exists(result):
        download_file_hash = calculate_hash(result)

        if download_file_hash == expected_hash.upper():
            log_info(f"The {name} hash matched.")

            downloaded.append(f"{name}@{version}")

        else:
            log_error(f"SHA256 mismatch! Removing {result}")
            print(
                f"{Fore.RED + Style.BRIGHT}"
                f"SHA256 mismatch! Removing {result}"
            )

            failed.append(f"{name}@{version}")
            os.remove(result)
    else:
        log_error(f"Failed to download {name}@{version}")
        failed.append(f"{name}@{version}")