import pathlib
import zipfile

FILES = ["src/__init__.py", "src/validate.py", "src/lambda_function.py"]

with zipfile.ZipFile("function.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in FILES:
        z.write(pathlib.Path(f), pathlib.Path(f).as_posix())

print("Built function.zip with:", FILES)