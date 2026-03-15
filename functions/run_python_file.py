import os
import subprocess
from google.genai import types

schema_run_python_file= types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file with optional command-line arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
        "file_path": types.Schema(
            type=types.Type.STRING,
            description="The path to the Python file to execute",
        ),

        "args": types.Schema(
            type=types.Type.ARRAY,
            description="Optional list of command-line arguments",
            items=types.Schema(type=types.Type.STRING),
            ),
        },

        required=["file_path"],
    ),
)

def run_python_file(working_directory, file_path, args= None):

    try:
        curr_abs_path = os.path.abspath(working_directory)
        joint_with_file = os.path.join(curr_abs_path, file_path)
        norm_path = os.path.normpath(joint_with_file)

        is_valid = os.path.commonpath([curr_abs_path, norm_path]) == curr_abs_path

        if not is_valid:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(norm_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        
        if not norm_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        

        command = ["python", norm_path]
        if args: 
            command.extend(args)

        result = subprocess.run(command, cwd=curr_abs_path, capture_output=True, text=True, timeout=30)
        
        output_parts = []

        if result.returncode != 0:
            output_parts.append(f'Process exited with code {result.returncode}')

        if result.stdout:
            output_parts.append(f"STDOUT:\n{result.stdout}")
        if result.stderr:
            output_parts.append(f"STDERR:\n{result.stderr}")
        if not result.stdout and not result.stderr:
            output_parts.append("No output produced")

        return "\n".join(output_parts)

    except Exception as e:
        return f"Error: executing Python file: {e}"
