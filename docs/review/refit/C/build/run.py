import sys, runpy, os
os.chdir("/mnt/user-data/outputs/docs/review/refit/C/build"); sys.path.insert(0, ".")
runpy.run_path(sys.argv[1], run_name="__main__")
