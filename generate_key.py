import subprocess
import os

key_path = "pos_key"
if os.path.exists(key_path):
    os.remove(key_path)
if os.path.exists(key_path + ".pub"):
    os.remove(key_path + ".pub")

subprocess.run(["ssh-keygen", "-t", "rsa", "-b", "2048", "-f", "pos_key", "-N", ""], check=True)
print("Key generated successfully")
