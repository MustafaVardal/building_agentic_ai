import os
import sys
from google import genai
from dotenv import load_dotenv
import argparse
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions, call_function

model_name = "gemini-2.5-flash"
parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help = "User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args= parser.parse_args()

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if api_key == None:
    raise RuntimeError("does not have api key")


client = genai.Client(api_key=api_key)

for _ in range(20):
    response = client.models.generate_content(
        model=model_name,
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt
            ),
    )

    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    if not response.function_calls:
        print(response.text)
        sys.exit(0)

    function_responses =[]
    for f_call in response.function_calls:
        result = call_function(f_call, args.verbose)

        function_responses.append(result.parts[0])

    messages.append(types.Content(role="user", parts=function_responses))

print("Maximum iterations reached!")

sys.exit(1)


function_results = []

for part in response.candidates[0].content.parts:
    if part.function_call:
        function_call_result = call_function(part.function_call, verbose=args.verbose)

        if not function_call_result.parts:
            raise Exception("No parts in function call result")

        if function_call_result.parts[0].function_response is None:
            raise Exception("Function response is None")

        if function_call_result.parts[0].function_response.response is None:
            raise Exception("Response field is None")

        function_results.append(function_call_result.parts[0])

        if args.verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")
if args.verbose:
    print("User prompt: ", args.user_prompt)
    print("Prompt tokens: ", response.usage_metadata.prompt_token_count)
    print("Response tokens: ", response.usage_metadata.candidates_token_count)

if response.function_calls:
    for function_call in response.function_calls:
        print(f"Calling function: {function_call.name}({function_call.args})")
else:
    print("Response:")
    print(response.text)
