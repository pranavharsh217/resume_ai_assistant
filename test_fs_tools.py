
from fs_tools import (
    read_file,
    list_files,
    write_file,
    search_in_file
)

print("\n--- READ FILE ---")
print(read_file("resumes/sample.txt"))

print("\n--- LIST FILES ---")
print(list_files("resumes", ".txt"))

print("\n--- SEARCH FILE ---")
print(search_in_file("resumes/sample.txt", "Python"))

print("\n--- WRITE FILE ---")
print(write_file(
    "output/john_summary.txt",
    "John Doe is a Python developer with Django experience."
))

print("\n--- ALL TESTS COMPLETED ---")
