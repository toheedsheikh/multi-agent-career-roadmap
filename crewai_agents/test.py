import ollama

response = ollama.chat(
    model='llama3.2:latest',
    messages=[
        {'role': 'user', 'content': 'Hello! Write a short poem about AI.'}
    ]
)

print(response['message']['content'])



# from transformers import AutoTokenizer, AutoModelForCausalLM
# import torch

# # 🔹 Replace this with your local model folder path
# model_path = r"C:\\Users\\user\\.ollama\\models\\manifests\\registry.ollama.ai\\libraryllama-3.2"

# # Load tokenizer and model
# tokenizer = AutoTokenizer.from_pretrained(model_path)
# model = AutoModelForCausalLM.from_pretrained(
#     model_path,
#     torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
#     device_map="auto"
# )

# # 🔹 Input prompt
# prompt = "Explain quantum computing in simple terms."

# # Tokenize
# inputs = tokenizer(prompt, return_tensors="pt").to(model.device)

# # Generate output
# with torch.no_grad():
#     outputs = model.generate(
#         **inputs,
#         max_new_tokens=150,
#         temperature=0.7,
#         top_p=0.9
#     )

# # Decode and print
# response = tokenizer.decode(outputs[0], skip_special_tokens=True)
# print("Model response:\n", response)
