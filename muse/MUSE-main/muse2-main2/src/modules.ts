import { Express } from "express";
import { GlobalRoutes } from "./decorators";
import { PromptsRoutes } from "./useCases/prompts/prompts.route";


@GlobalRoutes([PromptsRoutes])
export class AppGlobalRoutes {
  startModule(app: Express): void {}
}


