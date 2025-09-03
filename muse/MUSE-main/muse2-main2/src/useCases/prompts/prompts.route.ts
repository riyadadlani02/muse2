import { Route } from "../../decorators/module.decorator";
import { promptsController } from "./prompts.controller";

@Route([promptsController])
export class PromptsRoutes {
}
