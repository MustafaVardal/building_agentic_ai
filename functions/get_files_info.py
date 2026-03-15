import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
                ),
            },
        ),
)

def get_files_info(working_directory, directory="."):
    try:
        
        current_dir_abs = os.path.abspath(working_directory)


        joined = os.path.join(current_dir_abs, directory)
        target_path = os.path.normpath(joined)
        
        valid_target = os.path.commonpath([current_dir_abs, target_path]) == current_dir_abs
        

        if valid_target == False:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        
        if not os.path.isdir(target_path):
            return f'Error: "{directory}" is not a directory'
        
        result = []


        for filename in os.listdir(target_path):
            filepath = os.path.join(target_path, filename)
            size = os.path.getsize(filepath)
            isDirectory = os.path.isdir(filepath)
            result.append(f"- {filename}: file_size={size} bytes, is_dir={isDirectory}")
        return "\n".join(result)
        

    except Exception as e:
        return f"Error: {e}"
