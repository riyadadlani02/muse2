
import { json } from "express";
import { Injectable } from "../../decorators";
import { OpenAIClient } from "../../providers/openai/openAiClient";
import { PrismaService } from "../../providers/prisma/prismaClient";
import { CreatePromptDto } from "./dto/createPrompt.dto";
import { PromptUtils } from "./prompts.utils";

export class PromptsUseCase {
  private readonly prisma: PrismaService 
  private readonly openAi: OpenAIClient 
  private readonly utils: PromptUtils 
  constructor (){
    this.prisma =new PrismaService() 
    this.openAi = new OpenAIClient()
    this.utils = new PromptUtils()
  }
  async executeCreateprompts(dto: CreatePromptDto) {
    try{
      const prompts = this.utils.handleProcessedPrompts(dto.prompt)
      const response = await this.openAi.client.completions.create({
        model: "gpt-3.5-turbo-instruct",
        prompt: prompts, 
        max_tokens: 2000,
        temperature: 0.2, 
      });
      const apiResponseText = response.choices[0].text;
      const jsontext = JSON.parse(apiResponseText)
      return jsontext;
    }catch(error){
      console.error("Error processing text input with OpenAI API:", error);
      throw error;
    }

  }

  async executeReadprompts() {
    // Implement the read use case logic here
  }

  async executeUpdateprompts() {
    // Implement the update use case logic here
  }

  async executeDeleteprompts() {
    // Implement the delete use case logic here
  }
}


