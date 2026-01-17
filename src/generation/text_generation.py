from openai import OpenAI


def auth_client(key):
    return OpenAI(
        api_key=key,
    )


def generate_response(model, client, instruction, prompt):
        
    response = client.responses.create(
        model = model,
        instructions = instruction,
        input = prompt,
    )
    
    return response.output_text


def generate_response_with_context(model, client, instruction, prompt, previous_generations):

    n_historical_generations = len(previous_generations)

    history_prompt = f"""\
    \n\nI am also providing previous {n_historical_generations} generations. Generate a text that has totally different topic and content from the previous generations with zero overlap. Completely change the topic. These are the historical generations:
    """

    for index, prev_gen in enumerate(previous_generations): 
        history_prompt = history_prompt + f"\n\nPrevious Generation {index+1}:\n\n" + prev_gen

    prompt = prompt + history_prompt

    response = client.responses.create(
        model = model,
        instructions = instruction,
        input = prompt,
    )
    
    return response.output_text