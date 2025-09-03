import OpenAI  from "openai";

export class OpenAIClient{
  public readonly client: OpenAI
  constructor(){
    this.client = new OpenAI({
      apiKey: process.env.OPENAI_KEY
    });
  }

}