import { Controller, Post, Get, Put, Delete } from "../../decorators";
import { Request, Response } from "express";
import { PromptsUseCase } from "./prompts.service";

@Controller('/prompts', '1')
export class promptsController {
  private readonly promptsService: PromptsUseCase
  constructor(){
    this.promptsService = new PromptsUseCase();
  }
  @Post("")
  async handleCreateprompts(request: Request, response: Response) {
    const {prompt} = request.body;
    try {
      const result = await this.promptsService.executeCreateprompts({ prompt });
      return response.json({ message: result });
    } catch (error) {
      return response.status(500).json({ error: "An error occurred" });
    }
  }

  @Get("")
  async handleReadprompts(request: Request, response: Response) {
    // Handle reading a resource
    return response.json({ message: "Read prompts" });
  }

  @Put("/:id")
  async handleUpdateprompts(request: Request, response: Response) {
    // Handle updating a resource by ID
    return response.json({ message: "Update prompts" });
  }

  @Delete("/:id")
  async handleDeleteprompts(request: Request, response: Response) {
    // Handle deleting a resource by ID
    return response.json({ message: "Delete prompts" });
  }
}
