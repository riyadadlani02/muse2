import { Request, Response } from "express";

export interface IHttp{
  request: Request,
  response: Response
}