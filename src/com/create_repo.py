from colorama import Fore, Style
import os, json
from datetime import datetime

def create_repo():
    print(Fore.BLUE +  "Create Repo")

    name = input("Name:")
    author = input("Author:")
    base_url = input("Base url:")
    time = datetime.now()
    time = time.strftime("%Y:%m:%d")

    repo_conf = {
        "repo": name,
        "author": author,
        "updated": time,
        "base_url": base_url,
        "packages": []
    }

    dir = f"{name}_repo"

    if not os.path.exists(dir):
        os.makedirs(F"{dir}/packages")

create_repo()