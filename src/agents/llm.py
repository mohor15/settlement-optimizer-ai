from ollama import chat


class OllamaLLM:

    def __init__(self):
        self.model = "qwen3:8b"

    def invoke(self, prompt):

        print("[LLM] Sending request...")

        response = chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],

            options={

                # BIGGEST FIX
                "num_predict": 1500,

                # Keep deterministic
                "temperature": 0,

                # Smaller context
                "num_ctx": 3072,

                # Faster decoding
                #"top_p": 0.9,

                # Disable long reasoning
                #"think": False,
            },
        )

        print("[LLM] Response received.")

        class Result:
            pass

        result = Result()

        result.content = response["message"]["content"]

        return result


def get_llm():
    return OllamaLLM()