from colorama import Fore, Style
import os, json
from datetime import datetime

def create_repo():
    print(Fore.BLUE + "Create Repo" + Style.RESET_ALL)

    name = input("Name: ")
    author = input("Author: ")
    base_url = input("Base url: ")
    
    time = datetime.now().strftime("%Y-%m-%d")

    repo_conf = {
        "repo": name,
        "author": author,
        "updated": time,
        "base_url": base_url,
        "packages": [],
        "_comment": "THIS REPOSITORY WAS CREATED WITH ZAP'S REPO_TOOLS"
    }

    dir_name = f"{name}_repo"
    index_path = os.path.join(dir_name, "index.json")

    packages_dir = os.path.join(dir_name, "packages")
    if not os.path.exists(packages_dir):
        os.makedirs(packages_dir)

    with open(index_path, "w", encoding="utf-8") as file:
        json.dump(repo_conf, file, indent=4, ensure_ascii=False)

    print(Fore.GREEN + f"\nRepository '{name}' created successfully in ./{dir_name}/" + Style.RESET_ALL)

create_repo()