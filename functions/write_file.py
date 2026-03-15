import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write the content of a specified file relative to the working directory",
    parameters = types.Schema(
        type=types.Type.OBJECT,
        properties={
        "file_path": types.Schema(
            type=types.Type.STRING,
            description="The path to the file to write",
        ),
        "content": types.Schema(
            type=types.Type.STRING,
            description="Content to the file to write"
            ),
        },
        required=["file_path","content"]
    ),

)
def write_file(working_directory, file_path, content):
    try:    
        # Getting full path
        abs_path_curr = os.path.abspath(working_directory) 
        joint = os.path.join(abs_path_curr, file_path)
        norm_path_joint = os.path.normpath(joint)
        is_valid_path = os.path.commonpath([abs_path_curr, norm_path_joint]) == abs_path_curr
        
        if not is_valid_path:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        if os.path.isdir(norm_path_joint):
            return f'Error: Cannot write to "{file_path}" as it is a directory'

        os.makedirs(os.path.dirname(norm_path_joint), exist_ok=True)


        with open(norm_path_joint, "w") as f:

            f.write(content)

        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return f"Error: Could not write file. Reason {str(e)}"
