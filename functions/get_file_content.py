import os
from google.genai import types

schema_get_file_content= types.FunctionDeclaration(
    name="get_file_content",
    description="Read the content of a specified file relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to read"
                ),
        },
        required=["file_path"],
    )

)
def get_file_content(working_directory, file_path):
    try:
        current_dir = os.path.abspath(working_directory)
        fixed_path = os.path.join(current_dir, file_path)
        target_path = os.path.normpath(fixed_path)    


        is_valid = os.path.commonpath([current_dir, target_path]) == current_dir

        if not is_valid:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        MAX_CHARS = 10000
        with open(target_path, "r") as f:
            content = f.read(MAX_CHARS)
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            return content
    except Exception as e:
        return f"Error: {e}"
