import { Request, Response, NextFunction } from 'express';
import logger from '../utils/logger';

export default function errorHandler(err: any, req: Request, res: Response, next: NextFunction) {
  logger.error(`${err.message || 'Server Error'}`);
  const status = err.status || 500;
  res.status(status).json({
    success: false,
    error: err.message || 'Internal Server Error',
  });
}

