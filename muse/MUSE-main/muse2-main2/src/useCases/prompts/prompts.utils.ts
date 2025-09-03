export class PromptUtils{
  constructor(){}
  handleProcessedPrompts(prompt: string) : string{
    const processedPrompt = `
    Given the following task description:

    "${prompt}"

    return to me a array of json that i can convert directly in my code following this structure:
    if type action
    {
      "type": action 
      "description": [description of the action or loop]
    }
    if type loop: 
    {
      "type": loop
      "description: [description of the loop]
      "steps": [
        "type": [action|loop ],
        "description": ["description of the action or loop"]
      ]
    }
    Output the structured steps as a Array of json.
  `;

  return processedPrompt
  }
}